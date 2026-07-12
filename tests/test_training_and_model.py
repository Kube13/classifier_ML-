from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pytest

from src.config import CATEGORIES, DEFAULT_LABELS_OUT, DEFAULT_METADATA_OUT, DEFAULT_MODEL_OUT
from src.inference.predict import load_bundle, predict_text
from src.training.train import build_calibrated_svm_pipeline, build_logistic_regression_pipeline
from conftest import synthetic_rows


def _tiny_config() -> dict:
    return {
        "seed": 42,
        "features": {
            "word": {
                "ngram_range": [1, 2],
                "min_df": 1,
                "max_features": 1000,
                "lowercase": True,
            },
            "char": {
                "analyzer": "char_wb",
                "ngram_range": [3, 4],
                "min_df": 1,
                "max_features": 1000,
                "lowercase": True,
            },
        },
        "models": {
            "logistic_regression": {
                "C": 1.0,
                "class_weight": "balanced",
                "max_iter": 500,
                "solver": "lbfgs",
            },
            "calibrated_linear_svm": {
                "C": 1.0,
                "class_weight": "balanced",
                "dual": "auto",
                "calibration_method": "sigmoid",
                "calibration_cv": 3,
            },
        },
    }


def _xy(rows_per_label: int = 3):
    rows = synthetic_rows(rows_per_label)
    return [row["text"] for row in rows], np.asarray([row["label"] for row in rows])


def test_training_pipelines_fit_on_sample_data():
    x_values, y_values = _xy(3)
    lr = build_logistic_regression_pipeline(_tiny_config())
    svm = build_calibrated_svm_pipeline(_tiny_config())

    lr.fit(x_values, y_values)
    svm.fit(x_values, y_values)

    assert set(lr.classes_) == set(CATEGORIES)
    assert set(svm.classes_) == set(CATEGORIES)


def test_probability_outputs_sum_to_one_for_lr_and_calibrated_svm():
    x_values, y_values = _xy(3)
    lr = build_logistic_regression_pipeline(_tiny_config()).fit(x_values, y_values)
    svm = build_calibrated_svm_pipeline(_tiny_config()).fit(x_values, y_values)

    assert np.isclose(lr.predict_proba([x_values[0]])[0].sum(), 1.0, atol=1e-6)
    assert np.isclose(svm.predict_proba([x_values[0]])[0].sum(), 1.0, atol=1e-6)


def test_saved_model_can_be_loaded_and_prediction_uses_labels_json(tmp_path: Path):
    x_values, y_values = _xy(3)
    model = build_logistic_regression_pipeline(_tiny_config()).fit(x_values, y_values)
    model_path = tmp_path / "model.joblib"
    labels_path = tmp_path / "labels.json"
    metadata_path = tmp_path / "metadata.json"

    joblib.dump({"pipeline": model, "labels": CATEGORIES}, model_path)
    labels_path.write_text(json.dumps(CATEGORIES), encoding="utf-8")
    metadata_path.write_text(json.dumps({"model_version": "test", "language": "en"}), encoding="utf-8")

    load_bundle.cache_clear()
    runtime = load_bundle(str(model_path), str(labels_path), str(metadata_path))
    result = predict_text(
        "python code api sample",
        top_k=3,
        model_path=str(model_path),
        labels_path=str(labels_path),
        metadata_path=str(metadata_path),
    )

    assert runtime["labels"] == CATEGORIES
    assert result["labels"] == CATEGORIES
    assert {pred["label"] for pred in result["predictions"]}.issubset(set(CATEGORIES))


def test_final_saved_artifact_loads_and_predicts_canonical_labels():
    if not DEFAULT_MODEL_OUT.exists():
        pytest.skip("Local model artifact is not tracked; train locally or download a reviewed release asset.")
    assert DEFAULT_LABELS_OUT.exists()
    assert DEFAULT_METADATA_OUT.exists()

    load_bundle.cache_clear()
    runtime = load_bundle(str(DEFAULT_MODEL_OUT), str(DEFAULT_LABELS_OUT), str(DEFAULT_METADATA_OUT))
    result = predict_text(
        "I finished building my React portfolio",
        top_k=3,
        model_path=str(DEFAULT_MODEL_OUT),
        labels_path=str(DEFAULT_LABELS_OUT),
        metadata_path=str(DEFAULT_METADATA_OUT),
    )

    assert runtime["labels"] == CATEGORIES
    assert result["labels"] == CATEGORIES
    assert result["model_version"] == "english-baseline-v1"
    assert len(result["predictions"]) == 3
    assert {pred["label"] for pred in result["predictions"]}.issubset(set(CATEGORIES))
    assert all(0 <= pred["probability"] <= 1 for pred in result["predictions"])
