#!/usr/bin/env python3
"""Read-only repository audit for the V1 SNS classifier checkpoint."""

from __future__ import annotations

import ast
import csv
import json
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
CATEGORIES = [
    "Programming", "Game", "Music", "Job hunting", "Daily life", "Design", "Learning",
    "Food", "Humor", "Trivia", "Math", "Other", "Poem", "Anime", "Science", "Sports",
    "Movie", "Hobby", "Animal", "Illust",
]


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT)).replace("\\", "/")


def read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, Any]], str | None]:
    if path.stat().st_size == 0:
        return [], [], "empty_file"
    try:
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            return list(reader.fieldnames or []), rows, None
    except Exception as exc:  # pragma: no cover - audit defensive path
        return [], [], f"read_error: {exc}"


def read_json_rows(path: Path) -> tuple[list[str], list[dict[str, Any]], str | None, str]:
    if path.stat().st_size == 0:
        return [], [], "empty_file", "empty"
    try:
        with path.open(encoding="utf-8") as f:
            obj = json.load(f)
    except Exception as exc:  # pragma: no cover - audit defensive path
        return [], [], f"read_error: {exc}", "unknown"

    if isinstance(obj, list):
        rows = [r for r in obj if isinstance(r, dict)]
        schema = sorted({k for row in rows for k in row.keys()})
        non_object = len(obj) - len(rows)
        err = f"non_object_rows: {non_object}" if non_object else None
        return schema, rows, err, "list"
    if isinstance(obj, dict):
        return sorted(obj.keys()), [], None, "dict"
    return [], [], f"unsupported_json_root: {type(obj).__name__}", type(obj).__name__


def dataset_stats(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    json_root = None
    if suffix == ".csv":
        schema, rows, read_error = read_csv_rows(path)
    elif suffix == ".json":
        schema, rows, read_error, json_root = read_json_rows(path)
    else:
        schema, rows, read_error = [], [], "unsupported_file_type"

    has_text_label = "text" in schema and "label" in schema
    label_counts: Counter[str] = Counter()
    invalid_rows: list[dict[str, Any]] = []
    pair_counts: Counter[tuple[str, str]] = Counter()
    text_to_labels: dict[str, set[str]] = defaultdict(set)

    for idx, row in enumerate(rows, start=2 if suffix == ".csv" else 1):
        text = row.get("text")
        label = row.get("label")
        source = row.get("source")
        reasons: list[str] = []

        if has_text_label:
            text_s = "" if text is None else str(text)
            label_s = "" if label is None else str(label)
            if text_s.strip() == "":
                reasons.append("empty_text")
            if label_s.strip() == "":
                reasons.append("empty_label")
            if label_s.strip() and label_s.strip() not in CATEGORIES:
                reasons.append("unknown_label")
            if reasons:
                invalid_rows.append({
                    "row": idx,
                    "reasons": reasons,
                    "text": text_s,
                    "label": label_s,
                    "source": source,
                })
            else:
                label_counts[label_s.strip()] += 1
                pair_counts[(text_s, label_s.strip())] += 1
                text_to_labels[text_s].add(label_s.strip())

    duplicate_pairs = [
        {"text": text, "label": label, "count": count}
        for (text, label), count in pair_counts.items()
        if count > 1
    ]
    duplicate_pairs.sort(key=lambda item: (-item["count"], item["label"], item["text"]))

    conflicts = [
        {"text": text, "labels": sorted(labels), "label_count": len(labels)}
        for text, labels in text_to_labels.items()
        if len(labels) > 1
    ]
    conflicts.sort(key=lambda item: (-item["label_count"], item["text"]))

    return {
        "path": rel(path),
        "bytes": path.stat().st_size,
        "format": suffix.lstrip("."),
        "json_root": json_root,
        "schema": schema,
        "rows": len(rows),
        "read_error": read_error,
        "has_text_label": has_text_label,
        "invalid_rows": invalid_rows,
        "invalid_row_count": len(invalid_rows),
        "label_counts": dict(sorted(label_counts.items())),
        "duplicate_pair_groups": duplicate_pairs,
        "duplicate_pair_group_count": len(duplicate_pairs),
        "duplicate_pair_extra_rows": sum(item["count"] - 1 for item in duplicate_pairs),
        "conflicting_texts": conflicts,
        "conflicting_text_count": len(conflicts),
    }


def load_model_summary(path: Path) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "path": rel(path),
        "bytes": path.stat().st_size,
        "load_error": None,
    }
    try:
        import joblib
    except Exception as exc:  # pragma: no cover - environment dependent
        summary["load_error"] = f"joblib_unavailable: {exc}"
        return summary

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            bundle = joblib.load(path)
        except Exception as exc:  # pragma: no cover - environment dependent
            summary["load_error"] = str(exc)
            summary["load_warnings"] = [str(w.message) for w in caught]
            return summary
    summary["load_warnings"] = [str(w.message) for w in caught]

    summary["bundle_type"] = type(bundle).__name__
    if isinstance(bundle, dict):
        summary["bundle_keys"] = sorted(bundle.keys())
        model = bundle.get("pipeline") or bundle.get("model")
        labels = bundle.get("labels")
        summary["bundle_label_count"] = len(labels) if isinstance(labels, list) else None
    else:
        summary["bundle_keys"] = None
        model = bundle

    summary["model_type"] = type(model).__name__ if model is not None else None
    summary["has_predict_proba"] = bool(model is not None and hasattr(model, "predict_proba"))
    classes = getattr(model, "classes_", None)
    summary["classes_count"] = len(classes) if classes is not None else 0

    steps = getattr(model, "steps", None)
    if steps:
        summary["pipeline_steps"] = [
            {"name": name, "type": type(step).__name__}
            for name, step in steps
        ]
        clf = dict(steps).get("clf")
    else:
        summary["pipeline_steps"] = None
        clf = model

    summary["classifier_type"] = type(clf).__name__ if clf is not None else None
    summary["probability_source"] = classify_probability_source(clf, model)
    return summary


def classify_probability_source(clf: Any, model: Any) -> str:
    clf_name = type(clf).__name__ if clf is not None else ""
    if clf_name == "CalibratedClassifierCV":
        return "calibrated_probabilities"
    if clf_name == "LogisticRegression":
        return "native_logistic_regression_probabilities"
    if model is not None and hasattr(model, "predict_proba"):
        return f"predict_proba_available_via_{clf_name or type(model).__name__}"
    if model is not None and hasattr(model, "decision_function"):
        return "decision_scores_only"
    return "no_probability_or_decision_api_detected"


def metric_summary(path: Path) -> dict[str, Any]:
    out: dict[str, Any] = {"path": rel(path), "bytes": path.stat().st_size, "read_error": None}
    try:
        with path.open(encoding="utf-8") as f:
            obj = json.load(f)
    except Exception as exc:
        out["read_error"] = str(exc)
        return out

    if isinstance(obj, dict) and "matrix" in obj:
        matrix = obj.get("matrix") or []
        labels = obj.get("labels") or []
        out.update({
            "kind": "confusion_matrix",
            "labels": labels,
            "rows": len(matrix),
            "columns": len(matrix[0]) if matrix else 0,
            "total": sum(sum(int(v) for v in row) for row in matrix),
        })
    elif isinstance(obj, dict):
        out.update({
            "kind": "classification_report",
            "accuracy": obj.get("accuracy"),
            "macro_f1": (obj.get("macro avg") or {}).get("f1-score"),
            "weighted_f1": (obj.get("weighted avg") or {}).get("f1-score"),
            "labels": sorted(k for k, v in obj.items() if isinstance(v, dict) and k not in {"macro avg", "weighted avg"}),
        })
    else:
        out.update({"kind": type(obj).__name__})
    return out


def endpoints_from_fastapi_file(path: Path) -> list[dict[str, str]]:
    endpoints: list[dict[str, str]] = []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except Exception:
        return endpoints
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for dec in node.decorator_list:
            if not isinstance(dec, ast.Call):
                continue
            func = dec.func
            if (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id == "app"
                and func.attr in {"get", "post", "put", "delete", "patch"}
                and dec.args
                and isinstance(dec.args[0], ast.Constant)
            ):
                endpoints.append({"method": func.attr.upper(), "path": str(dec.args[0].value), "function": node.name})
    return endpoints


def split_overlap() -> dict[str, Any]:
    split_dir = ROOT / "data" / "splits"
    texts_by_split: dict[str, set[str]] = {}
    for split in ("train", "valid", "test"):
        path = split_dir / f"{split}.csv"
        schema, rows, _ = read_csv_rows(path) if path.exists() else ([], [], "missing")
        if "text" in schema:
            texts_by_split[split] = {str(row.get("text", "")) for row in rows if str(row.get("text", "")).strip()}
        else:
            texts_by_split[split] = set()

    overlaps = {}
    names = sorted(texts_by_split)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            overlaps[f"{left}_vs_{right}"] = len(texts_by_split[left] & texts_by_split[right])
    return overlaps


def print_table(headers: list[str], rows: list[list[Any]]) -> None:
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        print("| " + " | ".join(str(cell) for cell in row) + " |")


def main() -> None:
    datasets = sorted((ROOT / "data").rglob("*.csv")) + sorted((ROOT / "data").rglob("*.json"))
    dataset_reports = [dataset_stats(path) for path in datasets]

    models = sorted((ROOT / "models").rglob("*.joblib")) + sorted((ROOT / "dist").rglob("*.joblib"))
    model_reports = [load_model_summary(path) for path in models]

    metrics = sorted((ROOT / "models" / "metrics").rglob("*.json"))
    metric_reports = [metric_summary(path) for path in metrics]

    print("# V1 Repository Audit Data")
    print()

    print("## Dataset Files")
    print_table(
        ["file", "bytes", "schema/root", "rows", "invalid", "dup pairs", "dup extra", "conflicts"],
        [
            [
                d["path"],
                d["bytes"],
                ", ".join(d["schema"]) if d["schema"] else (d["json_root"] or ""),
                d["rows"],
                d["invalid_row_count"] if not d["read_error"] else d["read_error"],
                d["duplicate_pair_group_count"],
                d["duplicate_pair_extra_rows"],
                d["conflicting_text_count"],
            ]
            for d in dataset_reports
        ],
    )
    print()

    print("## Label Counts")
    for d in dataset_reports:
        if not d["label_counts"]:
            continue
        print(f"### {d['path']}")
        print_table(["label", "rows"], [[label, count] for label, count in d["label_counts"].items()])
        print()

    print("## Invalid Rows")
    for d in dataset_reports:
        if not d["invalid_rows"] and not d["read_error"]:
            continue
        print(f"### {d['path']}")
        if d["read_error"]:
            print(f"- Read/schema issue: {d['read_error']}")
        for row in d["invalid_rows"][:20]:
            print(f"- row {row['row']}: {','.join(row['reasons'])}; label={row['label']!r}; text={row['text']!r}")
        if len(d["invalid_rows"]) > 20:
            print(f"- ... {len(d['invalid_rows']) - 20} more")
        print()

    print("## Duplicate Text-Label Pairs")
    for d in dataset_reports:
        if not d["duplicate_pair_groups"]:
            continue
        print(f"### {d['path']}")
        for item in d["duplicate_pair_groups"][:20]:
            print(f"- count {item['count']}: [{item['label']}] {item['text']!r}")
        if len(d["duplicate_pair_groups"]) > 20:
            print(f"- ... {len(d['duplicate_pair_groups']) - 20} more groups")
        print()

    print("## Conflicting Duplicate Texts")
    for d in dataset_reports:
        if not d["conflicting_texts"]:
            continue
        print(f"### {d['path']}")
        for item in d["conflicting_texts"][:20]:
            print(f"- labels {item['labels']}: {item['text']!r}")
        if len(d["conflicting_texts"]) > 20:
            print(f"- ... {len(d['conflicting_texts']) - 20} more")
        print()

    print("## Model Artifacts")
    print_table(
        ["file", "bytes", "classifier", "proba", "classes", "warnings", "load_error"],
        [
            [
                m["path"],
                m["bytes"],
                m.get("classifier_type"),
                m.get("probability_source"),
                m.get("classes_count"),
                len(m.get("load_warnings") or []),
                m.get("load_error") or "",
            ]
            for m in model_reports
        ],
    )
    print()

    print("## Metric Reports")
    print_table(
        ["file", "kind", "accuracy", "macro_f1", "weighted_f1", "total"],
        [
            [
                m["path"],
                m.get("kind"),
                m.get("accuracy", ""),
                m.get("macro_f1", ""),
                m.get("weighted_f1", ""),
                m.get("total", ""),
            ]
            for m in metric_reports
        ],
    )
    print()

    print("## API Endpoints")
    api_roots = [
        ROOT / "src",
        ROOT / "scripts",
        ROOT / "tests",
        ROOT / "dist" / "sns_clf1_service",
    ]
    api_files: list[Path] = []
    api_files.extend(ROOT.glob("*.py"))
    for api_root in api_roots:
        if api_root.is_dir():
            api_files.extend(path for path in api_root.rglob("*.py") if "__pycache__" not in path.parts)
    api_files = sorted(set(api_files))
    endpoint_rows = []
    for path in api_files:
        for endpoint in endpoints_from_fastapi_file(path):
            endpoint_rows.append([rel(path), endpoint["method"], endpoint["path"], endpoint["function"]])
    if endpoint_rows:
        print_table(["file", "method", "path", "function"], endpoint_rows)
    else:
        print("No FastAPI route decorators found.")
    print()

    print("## Split Text Overlap")
    print(json.dumps(split_overlap(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
