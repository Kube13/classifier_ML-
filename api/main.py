from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from src.config import CATEGORIES, DEFAULT_LABELS_OUT, DEFAULT_METADATA_OUT, DEFAULT_MODEL_OUT
from src.dataset.common import normalize_text


MODEL_PATH = Path(os.environ.get("SNS_MODEL_PATH", str(DEFAULT_MODEL_OUT)))
LABELS_PATH = Path(os.environ.get("SNS_LABELS_PATH", str(DEFAULT_LABELS_OUT)))
METADATA_PATH = Path(os.environ.get("SNS_METADATA_PATH", str(DEFAULT_METADATA_OUT)))

app = FastAPI(
    title="SNS Post Classifier V1",
    description="English SNS post category classifier.",
    version="1.0.0",
)


class PredictRequest(BaseModel):
    text: str
    top_k: int = Field(default=3, ge=1, le=len(CATEGORIES))

    @field_validator("text")
    @classmethod
    def text_must_not_be_empty(cls, value: str) -> str:
        if not normalize_text(value):
            raise ValueError("text must not be empty")
        return value


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_runtime() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}")
    bundle = joblib.load(MODEL_PATH)
    model = bundle.get("pipeline") if isinstance(bundle, dict) else bundle
    if model is None and isinstance(bundle, dict):
        model = bundle.get("model")
    if model is None:
        raise RuntimeError("Loaded model bundle missing pipeline/model")

    labels = _read_json(LABELS_PATH, bundle.get("labels", CATEGORIES) if isinstance(bundle, dict) else CATEGORIES)
    metadata = _read_json(METADATA_PATH, {})
    return {"model": model, "labels": labels, "metadata": metadata}


def _runtime_or_503() -> dict[str, Any]:
    try:
        return load_runtime()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@app.get("/health")
def health() -> dict[str, Any]:
    try:
        runtime = load_runtime()
        return {
            "status": "ok",
            "model_path": str(MODEL_PATH),
            "labels_loaded": bool(runtime["labels"]),
            "model_version": runtime["metadata"].get("model_version"),
        }
    except Exception as exc:
        return {"status": "unavailable", "model_path": str(MODEL_PATH), "detail": str(exc)}


@app.get("/categories")
def categories() -> dict[str, Any]:
    runtime = _runtime_or_503()
    return {"language": runtime["metadata"].get("language", "en"), "categories": runtime["labels"]}


@app.get("/model-info")
def model_info() -> dict[str, Any]:
    runtime = _runtime_or_503()
    metadata = runtime["metadata"]
    return {
        "model_version": metadata.get("model_version"),
        "language": metadata.get("language", "en"),
        "selected_model_type": metadata.get("selected_model_type"),
        "supported_labels": metadata.get("supported_labels", runtime["labels"]),
        "probability_source": metadata.get("probability_source"),
        "uncertainty_strategy_status": metadata.get("uncertainty_strategy_status", {"uncertainty_enabled": False}),
    }


@app.post("/predict")
def predict(req: PredictRequest) -> dict[str, Any]:
    runtime = _runtime_or_503()
    model = runtime["model"]
    metadata = runtime["metadata"]
    if not hasattr(model, "predict_proba"):
        raise HTTPException(status_code=500, detail="Loaded model does not provide probability estimates")

    text = normalize_text(req.text)
    probs = model.predict_proba([text])[0]
    classes = list(model.classes_)
    k = min(req.top_k, len(classes))
    top = sorted(zip(classes, probs), key=lambda item: item[1], reverse=True)[:k]
    uncertainty_status = metadata.get("uncertainty_strategy_status", {"uncertainty_enabled": False})
    uncertainty_enabled = bool(uncertainty_status.get("uncertainty_enabled", False))

    return {
        "text": text,
        "language": metadata.get("language", "en"),
        "model_version": metadata.get("model_version"),
        "top_k": k,
        "predictions": [
            {"label": label, "probability": float(prob)}
            for label, prob in top
        ],
        "probability_source": metadata.get("probability_source"),
        "uncertainty_enabled": uncertainty_enabled,
        "uncertain": False if not uncertainty_enabled else None,
    }
