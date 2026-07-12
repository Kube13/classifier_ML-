from __future__ import annotations

import argparse
import json
import os
import platform
from datetime import datetime, timezone
from importlib import metadata as importlib_metadata
from pathlib import Path
from typing import Any

os.environ.setdefault("MPLCONFIGDIR", "/tmp/sns_classifier_matplotlib")

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

from src.config import CATEGORIES, DEFAULT_LABELS_OUT, DEFAULT_METADATA_OUT, DEFAULT_MODEL_OUT, PROJECT_ROOT, REPORTS_DIR
from src.dataset.common import file_sha256, read_csv_rows, validate_labels, validate_required_columns, write_json


def load_config(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml

        data = yaml.safe_load(text)
    except ModuleNotFoundError:
        data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a mapping: {path}")
    return data


def resolve_path(value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else PROJECT_ROOT / path


def stable_path(value: str | Path) -> str:
    path = resolve_path(value)
    try:
        return path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def load_dataset(path: Path) -> tuple[list[str], list[str], list[dict[str, str]]]:
    fieldnames, rows = read_csv_rows(path)
    validate_required_columns(fieldnames)
    validate_labels(row["label"] for row in rows)
    return [row["text"] for row in rows], [row["label"] for row in rows], rows


def build_features(config: dict[str, Any]) -> FeatureUnion:
    feature_config = config["features"]
    word = feature_config["word"]
    char = feature_config["char"]
    return FeatureUnion(
        [
            (
                "word_tfidf",
                TfidfVectorizer(
                    analyzer="word",
                    ngram_range=tuple(word["ngram_range"]),
                    min_df=word["min_df"],
                    max_features=word["max_features"],
                    lowercase=word["lowercase"],
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer=char["analyzer"],
                    ngram_range=tuple(char["ngram_range"]),
                    min_df=char["min_df"],
                    max_features=char["max_features"],
                    lowercase=char["lowercase"],
                ),
            ),
        ]
    )


def build_logistic_regression_pipeline(config: dict[str, Any]) -> Pipeline:
    model_cfg = config["models"]["logistic_regression"]
    clf = LogisticRegression(
        C=model_cfg["C"],
        class_weight=model_cfg["class_weight"],
        max_iter=model_cfg["max_iter"],
        solver=model_cfg["solver"],
        random_state=config["seed"],
    )
    return Pipeline([("features", build_features(config)), ("clf", clf)])


def build_calibrated_svm_pipeline(config: dict[str, Any]) -> Pipeline:
    model_cfg = config["models"]["calibrated_linear_svm"]
    base = LinearSVC(
        C=model_cfg["C"],
        class_weight=model_cfg["class_weight"],
        dual=model_cfg["dual"],
        random_state=config["seed"],
    )
    clf = CalibratedClassifierCV(
        estimator=base,
        method=model_cfg["calibration_method"],
        cv=model_cfg["calibration_cv"],
        n_jobs=1,
    )
    return Pipeline([("features", build_features(config)), ("clf", clf)])


def predict_top_k(model: Pipeline, text: str, top_k: int) -> list[dict[str, Any]]:
    if not hasattr(model, "predict_proba"):
        raise ValueError("Model does not expose predict_proba")
    probs = model.predict_proba([text])[0]
    classes = list(model.classes_)
    ranked = sorted(zip(classes, probs), key=lambda item: item[1], reverse=True)[:top_k]
    return [{"label": label, "probability": float(prob)} for label, prob in ranked]


def compute_metrics(y_true: list[str], y_pred: list[str]) -> dict[str, Any]:
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=CATEGORIES,
        zero_division=0,
    )
    per_class = {
        label: {
            "precision": float(precision[i]),
            "recall": float(recall[i]),
            "f1": float(f1[i]),
            "support": int(support[i]),
        }
        for i, label in enumerate(CATEGORIES)
    }
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "per_class": per_class,
    }


def evaluate_model(model: Pipeline, x_values: list[str], y_values: list[str]) -> dict[str, Any]:
    preds = list(model.predict(x_values))
    return {"predictions": preds, "metrics": compute_metrics(y_values, preds)}


def candidate_configuration(name: str, config: dict[str, Any]) -> dict[str, Any]:
    if name == "logistic_regression":
        classifier = {
            "type": "LogisticRegression",
            **config["models"]["logistic_regression"],
            "random_state": config["seed"],
        }
    elif name == "calibrated_linear_svm":
        svm_config = config["models"]["calibrated_linear_svm"]
        classifier = {
            "type": "CalibratedClassifierCV",
            "base_estimator": {
                "type": "LinearSVC",
                "C": svm_config["C"],
                "class_weight": svm_config["class_weight"],
                "dual": svm_config["dual"],
                "random_state": config["seed"],
            },
            "calibration_method": svm_config["calibration_method"],
            "calibration_cv": svm_config["calibration_cv"],
            "calibration_fit_data": "training split only",
        }
    else:
        raise ValueError(f"Unknown candidate: {name}")

    return {
        "feature_architecture": "FeatureUnion(word-level TF-IDF n-grams, character-level TF-IDF n-grams)",
        "features": config["features"],
        "classifier": classifier,
    }


def dependency_versions() -> dict[str, str]:
    packages = ["numpy", "scipy", "scikit-learn", "joblib", "pandas", "fastapi", "pydantic"]
    versions = {"python": platform.python_version()}
    for package in packages:
        try:
            versions[package] = importlib_metadata.version(package)
        except importlib_metadata.PackageNotFoundError:
            versions[package] = "not-installed"
    return versions


def write_model_comparison_md(path: Path, comparison: dict[str, Any]) -> None:
    rows = []
    for name, result in comparison["candidates"].items():
        metrics = result["validation_metrics"]
        rows.append(
            f"| {name} | {metrics['macro_f1']:.4f} | {metrics['weighted_f1']:.4f} | {metrics['accuracy']:.4f} |"
        )
    config_sections = []
    for name, result in comparison["candidates"].items():
        config_sections.extend(
            [
                f"### {name}",
                "",
                "```json",
                json.dumps(result["configuration"], indent=2, sort_keys=True),
                "```",
                "",
            ]
        )
    content = [
        "# Model Comparison",
        "",
        "Selection uses validation macro F1 as the primary metric. Ties are resolved using validation weighted F1, then validation accuracy, then the simpler Logistic Regression candidate.",
        "",
        "Training uses `data/splits/train.csv` only. Selection uses `data/splits/validation.csv` only. Test metrics were not computed until after selection.",
        "",
        "## Candidate Configurations",
        "",
        *config_sections,
        "## Validation Metrics",
        "",
        "| Candidate | Validation macro F1 | Validation weighted F1 | Validation accuracy |",
        "| --- | ---: | ---: | ---: |",
        *rows,
        "",
        "Per-class validation precision, recall, and F1 for all 20 labels are recorded in `reports/model_comparison.json`.",
        "",
        f"Selected model: `{comparison['selected_model']}`",
        "",
        comparison["selection_rationale"],
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(content), encoding="utf-8")


def write_classification_report_md(path: Path, y_true: list[str], y_pred: list[str], title: str) -> None:
    report = classification_report(y_true, y_pred, labels=CATEGORIES, digits=4, zero_division=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# {title}\n\n```text\n{report}\n```\n", encoding="utf-8")


def write_confusion_matrix_png(path: Path, y_true: list[str], y_pred: list[str]) -> None:
    matrix = confusion_matrix(y_true, y_pred, labels=CATEGORIES)
    fig, ax = plt.subplots(figsize=(12, 10))
    im = ax.imshow(matrix, interpolation="nearest", cmap="Blues")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set(
        xticks=range(len(CATEGORIES)),
        yticks=range(len(CATEGORIES)),
        xticklabels=CATEGORIES,
        yticklabels=CATEGORIES,
        ylabel="True label",
        xlabel="Predicted label",
        title="SNS Classifier V1 Confusion Matrix",
    )
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
    threshold = matrix.max() / 2 if matrix.size else 0
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            value = matrix[i, j]
            if value:
                ax.text(j, i, str(value), ha="center", va="center", color="white" if value > threshold else "black")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def likely_confusion_reason(true_label: str, predicted_label: str) -> str:
    pair = frozenset({true_label, predicted_label})
    pair_reasons = {
        frozenset({"Anime", "Illust"}): "Both labels can involve illustrated visual media; short posts may not say whether the subject is a show/franchise or the act/style of illustration.",
        frozenset({"Programming", "Learning"}): "Programming posts often mention studying, tutorials, or practice, making the learning intent and coding topic overlap.",
        frozenset({"Hobby", "Game"}): "Game playing can be described as a recreational activity, so generic leisure language can resemble Hobby.",
        frozenset({"Daily life", "Other"}): "Brief personal updates with few topical markers can fall between routine diary content and miscellaneous content.",
        frozenset({"Movie", "Anime"}): "Anime films and posts about watching animated media can carry both movie and anime cues.",
        frozenset({"Job hunting", "Programming"}): "Technical job-search posts often include coding-role vocabulary.",
        frozenset({"Job hunting", "Learning"}): "Interview preparation and skill-building posts can look like either career search or learning content.",
    }
    if pair in pair_reasons:
        return pair_reasons[pair]
    return "The post is short and likely lacks enough category-specific terms to separate these labels confidently."


def write_error_analysis(path: Path, rows: list[dict[str, str]], y_true: list[str], y_pred: list[str], model: Pipeline) -> None:
    probability_by_row: list[float | None] = [None] * len(rows)
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba([row["text"] for row in rows])
        class_to_index = {label: idx for idx, label in enumerate(model.classes_)}
        probability_by_row = [
            float(row_probs[class_to_index[pred]]) if pred in class_to_index else None
            for row_probs, pred in zip(probs, y_pred)
        ]

    mistakes = []
    for row, truth, pred, probability in zip(rows, y_true, y_pred, probability_by_row):
        if truth == pred:
            continue
        mistakes.append(
            {
                "text": row["text"],
                "true": truth,
                "predicted": pred,
                "probability": probability,
                "likely_reason": likely_confusion_reason(truth, pred),
            }
        )
    pair_counts: dict[tuple[str, str], int] = {}
    for mistake in mistakes:
        key = (mistake["true"], mistake["predicted"])
        pair_counts[key] = pair_counts.get(key, 0) + 1
    common_pairs = sorted(pair_counts.items(), key=lambda item: (-item[1], item[0]))

    lines = [
        "# Error Analysis",
        "",
        f"Total test errors: {len(mistakes)}",
        "",
        "## Most Common Confusions",
        "",
    ]
    if common_pairs:
        lines.extend(["| True | Predicted | Count |", "| --- | --- | ---: |"])
        for (truth, pred), count in common_pairs[:20]:
            lines.append(f"| {truth} | {pred} | {count} |")
    else:
        lines.append("No test errors.")

    lines.extend(["", "## Representative Errors", ""])
    for mistake in mistakes[:40]:
        text = mistake["text"].replace("|", "\\|")
        probability = "n/a" if mistake["probability"] is None else f"{mistake['probability']:.4f}"
        lines.append(
            f"- true `{mistake['true']}`, predicted `{mistake['predicted']}`, "
            f"probability `{probability}`: {text} Reason: {mistake['likely_reason']}"
        )

    overlap_pairs = [
        ("Anime", "Illust"),
        ("Programming", "Learning"),
        ("Hobby", "Game"),
        ("Daily life", "Other"),
        ("Movie", "Anime"),
        ("Job hunting", "Programming"),
        ("Job hunting", "Learning"),
    ]
    lines.extend(
        [
            "",
            "## Required Overlap Review",
            "",
            "| Label pair | Observed test errors | Notes |",
            "| --- | ---: | --- |",
        ]
    )
    for first, second in overlap_pairs:
        count = pair_counts.get((first, second), 0) + pair_counts.get((second, first), 0)
        lines.append(f"| {first} / {second} | {count} | {likely_confusion_reason(first, second)} |")
    lines.extend(
        [
            "",
            "These overlaps should be reviewed manually before public claims are made, especially for categories that can be topical (`Programming`, `Anime`, `Movie`) or intent-based (`Learning`, `Hobby`, `Job hunting`).",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def train_from_config(config_path: Path) -> dict[str, Any]:
    config = load_config(config_path)
    reports_dir = resolve_path(config["outputs"]["reports_dir"])
    models_dir = resolve_path(config["outputs"]["models_dir"])
    models_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    split_manifest_path = resolve_path(config["data"]["split_manifest"])
    split_manifest = json.loads(split_manifest_path.read_text(encoding="utf-8"))

    train_x, train_y, _train_rows = load_dataset(resolve_path(config["data"]["train"]))
    validation_x, validation_y, _validation_rows = load_dataset(resolve_path(config["data"]["validation"]))
    test_x, test_y, test_rows = load_dataset(resolve_path(config["data"]["test"]))
    split_manifest_hash = file_sha256(split_manifest_path)
    dependency_info = dependency_versions()

    candidates = {
        "logistic_regression": build_logistic_regression_pipeline(config),
        "calibrated_linear_svm": build_calibrated_svm_pipeline(config),
    }

    comparison: dict[str, Any] = {
        "model_version": config["model_version"],
        "language": config["language"],
        "selection_metric": "validation_macro_f1",
        "feature_config": config["features"],
        "training_config": config,
        "dependency_versions": dependency_info,
        "split_manifest_sha256": split_manifest_hash,
        "canonical_dataset_hash": split_manifest["source_hash"],
        "cleaned_dataset_hash": split_manifest["cleaned_dataset_hash"],
        "row_counts": {
            "train": len(train_x),
            "validation": len(validation_x),
            "test": len(test_x),
        },
        "candidates": {},
    }

    fitted_candidates: dict[str, Pipeline] = {}
    for name, model in candidates.items():
        model.fit(train_x, np.asarray(train_y))
        fitted_candidates[name] = model
        validation_result = evaluate_model(model, validation_x, validation_y)
        comparison["candidates"][name] = {
            "model_type": name,
            "configuration": candidate_configuration(name, config),
            "validation_metrics": validation_result["metrics"],
        }

    simplicity_preference = {"logistic_regression": 1, "calibrated_linear_svm": 0}
    selected_model = max(
        comparison["candidates"],
        key=lambda name: (
            comparison["candidates"][name]["validation_metrics"]["macro_f1"],
            comparison["candidates"][name]["validation_metrics"]["weighted_f1"],
            comparison["candidates"][name]["validation_metrics"]["accuracy"],
            simplicity_preference.get(name, 0),
        ),
    )
    selected_metrics = comparison["candidates"][selected_model]["validation_metrics"]
    runner_up = max(
        (name for name in comparison["candidates"] if name != selected_model),
        key=lambda name: comparison["candidates"][name]["validation_metrics"]["macro_f1"],
    )
    runner_up_metrics = comparison["candidates"][runner_up]["validation_metrics"]
    comparison["selected_model"] = selected_model
    comparison["tie_break_rule"] = [
        "validation_macro_f1",
        "validation_weighted_f1",
        "validation_accuracy",
        "simpler_model_preference",
    ]
    comparison["selection_rationale"] = (
        f"`{selected_model}` was selected because it had the highest validation macro F1 "
        f"({selected_metrics['macro_f1']:.4f}) compared with `{runner_up}` "
        f"({runner_up_metrics['macro_f1']:.4f}). No tie-breaker changed the selection. "
        "If macro F1 ties in a future run, validation weighted F1, validation accuracy, "
        "and then simpler Logistic Regression preference resolve the tie."
    )

    write_json(reports_dir / "model_comparison.json", comparison)
    write_model_comparison_md(reports_dir / "model_comparison.md", comparison)

    selected_pipeline = fitted_candidates[selected_model]
    test_result = evaluate_model(selected_pipeline, test_x, test_y)
    test_predictions = test_result["predictions"]
    test_metrics = test_result["metrics"]

    test_report = {
        "model_version": config["model_version"],
        "selected_model": selected_model,
        "metrics": test_metrics,
        "split": "test",
        "test_path": stable_path(config["data"]["test"]),
    }
    write_json(reports_dir / "test_metrics.json", test_report)
    write_classification_report_md(reports_dir / "classification_report.md", test_y, test_predictions, "Final Test Classification Report")
    write_confusion_matrix_png(reports_dir / "confusion_matrix.png", test_y, test_predictions)
    write_error_analysis(reports_dir / "error_analysis.md", test_rows, test_y, test_predictions, selected_pipeline)

    model_path = resolve_path(config["outputs"].get("model_path", str(DEFAULT_MODEL_OUT)))
    labels_path = resolve_path(config["outputs"].get("labels_path", str(DEFAULT_LABELS_OUT)))
    metadata_path = resolve_path(config["outputs"].get("metadata_path", str(DEFAULT_METADATA_OUT)))

    bundle = {
        "pipeline": selected_pipeline,
        "model": selected_pipeline,
        "labels": CATEGORIES,
        "model_version": config["model_version"],
        "language": config["language"],
        "selected_model_type": selected_model,
    }
    joblib.dump(bundle, model_path)
    write_json(labels_path, CATEGORIES)

    artifact_timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    probability_source = (
        "calibrated_svm_sigmoid"
        if selected_model == "calibrated_linear_svm"
        else "logistic_regression_predict_proba"
    )
    calibration_status = (
        {
            "enabled": True,
            "model": "CalibratedClassifierCV",
            "base_model": "LinearSVC",
            "method": config["models"]["calibrated_linear_svm"]["calibration_method"],
            "cv": config["models"]["calibrated_linear_svm"]["calibration_cv"],
            "fit_data": "training split only",
            "probability_source": probability_source,
        }
        if selected_model == "calibrated_linear_svm"
        else {
            "enabled": False,
            "model": "LogisticRegression",
            "probability_source": probability_source,
            "reason": "Logistic Regression exposes native predict_proba; no external calibration layer was fitted.",
        }
    )

    metadata_doc = {
        "model_version": config["model_version"],
        "training_date": artifact_timestamp,
        "artifact_creation_timestamp": artifact_timestamp,
        "language": config["language"],
        "supported_labels": CATEGORIES,
        "canonical_dataset_hash": split_manifest["source_hash"],
        "cleaned_dataset_hash": split_manifest["cleaned_dataset_hash"],
        "split_manifest_hash": split_manifest_hash,
        "training_row_count": len(train_x),
        "validation_row_count": len(validation_x),
        "test_row_count": len(test_x),
        "feature_configuration": config["features"],
        "selected_model_type": selected_model,
        "validation_metrics": selected_metrics,
        "test_metrics": test_metrics,
        "sklearn_version": dependency_info["scikit-learn"],
        "python_version": platform.python_version(),
        "probability_source": probability_source,
        "calibration_status": calibration_status,
        "uncertainty_strategy_status": {
            "uncertainty_enabled": False,
            "reason": "No validation-calibrated uncertainty threshold was established in Checkpoint 2.",
        },
    }
    write_json(metadata_path, metadata_doc)

    return {
        "comparison": comparison,
        "test_report": test_report,
        "model_path": str(model_path),
        "labels_path": str(labels_path),
        "metadata_path": str(metadata_path),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train and evaluate SNS classifier V1.")
    parser.add_argument("--config", required=True, help="Path to V1 training config.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = train_from_config(Path(args.config))
    comparison = result["comparison"]
    test_metrics = result["test_report"]["metrics"]
    print(f"Selected model: {comparison['selected_model']}")
    for name, candidate in comparison["candidates"].items():
        metrics = candidate["validation_metrics"]
        print(
            f"{name}: validation macro_f1={metrics['macro_f1']:.4f}, "
            f"weighted_f1={metrics['weighted_f1']:.4f}, accuracy={metrics['accuracy']:.4f}"
        )
    print(
        "Final test: "
        f"macro_f1={test_metrics['macro_f1']:.4f}, "
        f"weighted_f1={test_metrics['weighted_f1']:.4f}, "
        f"accuracy={test_metrics['accuracy']:.4f}"
    )
    print(f"Saved model: {result['model_path']}")


if __name__ == "__main__":
    main()
