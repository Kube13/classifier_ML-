from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import joblib
import pytest
from fastapi.testclient import TestClient

from src.config import CATEGORIES
from src.training.train import build_logistic_regression_pipeline
from conftest import synthetic_rows
from test_training_and_model import _tiny_config


@pytest.fixture
def api_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    rows = synthetic_rows(3)
    x_values = [row["text"] for row in rows]
    y_values = [row["label"] for row in rows]
    model = build_logistic_regression_pipeline(_tiny_config()).fit(x_values, y_values)

    model_path = tmp_path / "model.joblib"
    labels_path = tmp_path / "labels.json"
    metadata_path = tmp_path / "metadata.json"
    joblib.dump({"pipeline": model, "labels": CATEGORIES}, model_path)
    labels_path.write_text(json.dumps(CATEGORIES), encoding="utf-8")
    metadata_path.write_text(
        json.dumps({
            "model_version": "test-v1",
            "language": "en",
            "selected_model_type": "logistic_regression",
            "supported_labels": CATEGORIES,
            "probability_source": "logistic_regression_predict_proba",
            "uncertainty_strategy_status": {
                "uncertainty_enabled": False,
                "reason": "test metadata",
            },
        }),
        encoding="utf-8",
    )

    monkeypatch.setenv("SNS_MODEL_PATH", str(model_path))
    monkeypatch.setenv("SNS_LABELS_PATH", str(labels_path))
    monkeypatch.setenv("SNS_METADATA_PATH", str(metadata_path))
    sys.modules.pop("api.main", None)
    module = importlib.import_module("api.main")
    module.load_runtime.cache_clear()
    return TestClient(module.app)


def test_health(api_client: TestClient):
    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_categories_and_model_info(api_client: TestClient):
    categories = api_client.get("/categories")
    model_info = api_client.get("/model-info")

    assert categories.status_code == 200
    assert categories.json()["categories"] == CATEGORIES
    assert model_info.status_code == 200
    assert model_info.json()["model_version"] == "test-v1"
    assert model_info.json()["uncertainty_strategy_status"]["uncertainty_enabled"] is False


def test_predict_valid_request(api_client: TestClient):
    response = api_client.post("/predict", json={"text": "python code api portfolio", "top_k": 3})

    assert response.status_code == 200
    body = response.json()
    assert body["language"] == "en"
    assert body["model_version"] == "test-v1"
    assert body["uncertainty_enabled"] is False
    assert body["uncertain"] is False
    assert len(body["predictions"]) == 3
    assert {pred["label"] for pred in body["predictions"]}.issubset(set(CATEGORIES))
    assert all(0 <= pred["probability"] <= 1 for pred in body["predictions"])
    assert [pred["probability"] for pred in body["predictions"]] == sorted(
        [pred["probability"] for pred in body["predictions"]],
        reverse=True,
    )


def test_predict_top_k_result_count(api_client: TestClient):
    response = api_client.post("/predict", json={"text": "python code api portfolio", "top_k": 5})

    assert response.status_code == 200
    assert len(response.json()["predictions"]) == 5


def test_predict_empty_text_rejection(api_client: TestClient):
    response = api_client.post("/predict", json={"text": "   ", "top_k": 3})

    assert response.status_code == 422


@pytest.mark.parametrize("top_k", [0, 21])
def test_predict_top_k_validation(api_client: TestClient, top_k: int):
    response = api_client.post("/predict", json={"text": "python code api", "top_k": top_k})

    assert response.status_code == 422
