from __future__ import annotations

import argparse
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from src.config import DEFAULT_LABELS_OUT, DEFAULT_METADATA_OUT, DEFAULT_MODEL_OUT
from src.dataset.common import normalize_text


@lru_cache(maxsize=4)
def load_bundle(
    model_path: str = str(DEFAULT_MODEL_OUT),
    labels_path: str = str(DEFAULT_LABELS_OUT),
    metadata_path: str = str(DEFAULT_METADATA_OUT),
) -> dict[str, Any]:
    bundle = joblib.load(model_path)
    model = bundle.get("pipeline") if isinstance(bundle, dict) else bundle
    if model is None and isinstance(bundle, dict):
        model = bundle.get("model")
    if model is None:
        raise ValueError("Loaded bundle missing pipeline/model")

    labels_file = Path(labels_path)
    metadata_file = Path(metadata_path)
    labels = json.loads(labels_file.read_text(encoding="utf-8")) if labels_file.exists() else list(model.classes_)
    metadata = json.loads(metadata_file.read_text(encoding="utf-8")) if metadata_file.exists() else {}
    return {"model": model, "labels": labels, "metadata": metadata}


def predict_text(
    text: str,
    top_k: int = 3,
    model_path: str = str(DEFAULT_MODEL_OUT),
    labels_path: str = str(DEFAULT_LABELS_OUT),
    metadata_path: str = str(DEFAULT_METADATA_OUT),
) -> dict[str, Any]:
    clean_text = normalize_text(text)
    if not clean_text:
        raise ValueError("text must not be empty")

    runtime = load_bundle(model_path, labels_path, metadata_path)
    model = runtime["model"]
    if not hasattr(model, "predict_proba"):
        raise ValueError("Loaded model does not provide probability estimates")

    probs = model.predict_proba([clean_text])[0]
    classes = list(model.classes_)
    k = max(1, min(top_k, len(classes)))
    top = sorted(zip(classes, probs), key=lambda item: item[1], reverse=True)[:k]
    metadata = runtime["metadata"]
    uncertainty_status = metadata.get("uncertainty_strategy_status", {"uncertainty_enabled": False})
    uncertainty_enabled = bool(uncertainty_status.get("uncertainty_enabled", False))
    return {
        "text": clean_text,
        "language": metadata.get("language", "en"),
        "model_version": metadata.get("model_version"),
        "labels": runtime["labels"],
        "predictions": [{"label": label, "probability": float(prob)} for label, prob in top],
        "uncertainty_enabled": uncertainty_enabled,
        "uncertain": False if not uncertainty_enabled else None,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run V1 SNS classifier inference.")
    parser.add_argument("--model", default=str(DEFAULT_MODEL_OUT))
    parser.add_argument("--text", required=True)
    parser.add_argument("--top-k", type=int, default=3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = predict_text(args.text, args.top_k, args.model)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
