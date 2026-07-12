from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import httpx
import pytest

from src.config import CATEGORIES


pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


class FakeProbabilityModel:
    classes_ = list(CATEGORIES)

    def __init__(self) -> None:
        weights = list(range(len(self.classes_), 0, -1))
        total = sum(weights)
        self._probabilities = [weight / total for weight in weights]

    def predict_proba(self, texts: list[str]) -> list[list[float]]:
        return [list(self._probabilities) for _ in texts]


@pytest.fixture
def fake_runtime() -> dict[str, object]:
    return {
        "model": FakeProbabilityModel(),
        "labels": CATEGORIES,
        "metadata": {
            "model_version": "test-v1",
            "language": "en",
            "selected_model_type": "fake_probability_model",
            "supported_labels": CATEGORIES,
            "probability_source": "fixed_test_distribution",
            "uncertainty_strategy_status": {
                "uncertainty_enabled": False,
                "reason": "test metadata",
            },
        },
    }


@pytest.fixture
async def api_client(monkeypatch: pytest.MonkeyPatch, fake_runtime: dict[str, object]):
    sys.modules.pop("api.main", None)
    module = importlib.import_module("api.main")
    module.load_runtime.cache_clear()
    monkeypatch.setattr(module, "load_runtime", lambda: fake_runtime)
    transport = httpx.ASGITransport(app=module.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


async def test_health(api_client: httpx.AsyncClient):
    response = await api_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["api_version"] == "1.0.0"


async def test_categories_and_model_info(api_client: httpx.AsyncClient):
    categories = await api_client.get("/categories")
    model_info = await api_client.get("/model-info")

    assert categories.status_code == 200
    body = categories.json()
    assert [item["label"] for item in body["categories"]] == CATEGORIES
    assert all(item["description"] for item in body["categories"])
    assert model_info.status_code == 200
    assert model_info.json()["model_version"] == "test-v1"
    assert model_info.json()["api_version"] == "1.0.0"
    assert model_info.json()["supported_labels"] == CATEGORIES
    assert model_info.json()["max_text_chars"] == 500
    assert model_info.json()["uncertainty_strategy_status"]["uncertainty_enabled"] is False


async def test_root_page(api_client: httpx.AsyncClient):
    root = await api_client.get("/")

    assert root.status_code == 200
    assert "SNS Post Classifier" in root.text
    assert "English only" in root.text


async def test_predict_valid_request(api_client: httpx.AsyncClient):
    response = await api_client.post("/predict", json={"text": "python code api portfolio", "top_k": 3})

    assert response.status_code == 200
    body = response.json()
    assert body["language"] == "en"
    assert body["model_version"] == "test-v1"
    assert body["api_version"] == "1.0.0"
    assert "not stored" in body["privacy"]
    assert body["uncertainty_enabled"] is False
    assert body["uncertain"] is False
    assert len(body["predictions"]) == 3
    assert {pred["label"] for pred in body["predictions"]}.issubset(set(CATEGORIES))
    assert all(0 <= pred["probability"] <= 1 for pred in body["predictions"])
    assert [pred["probability"] for pred in body["predictions"]] == sorted(
        [pred["probability"] for pred in body["predictions"]],
        reverse=True,
    )


async def test_fake_probability_model_distribution_sums_to_one():
    probs = FakeProbabilityModel().predict_proba(["python code api"])[0]

    assert sum(probs) == pytest.approx(1.0)


async def test_predict_top_k_result_count(api_client: httpx.AsyncClient):
    response = await api_client.post("/predict", json={"text": "python code api portfolio", "top_k": 5})

    assert response.status_code == 200
    assert len(response.json()["predictions"]) == 5


@pytest.mark.parametrize("text", ["", "   "])
async def test_predict_empty_text_rejection(api_client: httpx.AsyncClient, text: str):
    response = await api_client.post("/predict", json={"text": text, "top_k": 3})

    assert response.status_code == 422


async def test_predict_max_text_length_validation(api_client: httpx.AsyncClient):
    response = await api_client.post("/predict", json={"text": "x" * 501, "top_k": 3})

    assert response.status_code == 422


@pytest.mark.parametrize("top_k", [0, 21])
async def test_predict_top_k_validation(api_client: httpx.AsyncClient, top_k: int):
    response = await api_client.post("/predict", json={"text": "python code api", "top_k": top_k})

    assert response.status_code == 422


async def test_missing_model_returns_clear_setup_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    labels_path = tmp_path / "labels.json"
    metadata_path = tmp_path / "metadata.json"
    labels_path.write_text(json.dumps(CATEGORIES), encoding="utf-8")
    metadata_path.write_text(json.dumps({"model_version": "missing-test", "language": "en"}), encoding="utf-8")

    monkeypatch.setenv("SNS_MODEL_PATH", str(tmp_path / "missing.joblib"))
    monkeypatch.setenv("SNS_LABELS_PATH", str(labels_path))
    monkeypatch.setenv("SNS_METADATA_PATH", str(metadata_path))
    sys.modules.pop("api.main", None)
    module = importlib.import_module("api.main")
    module.load_runtime.cache_clear()
    transport = httpx.ASGITransport(app=module.app)

    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        health = await client.get("/health")
        predict = await client.post("/predict", json={"text": "python code api", "top_k": 3})

    assert health.status_code == 200
    assert health.json()["status"] == "unavailable"
    assert "Traceback" not in health.text
    assert predict.status_code == 503
    assert predict.json()["detail"]["error"] == "model_unavailable"
    assert "Traceback" not in predict.text
