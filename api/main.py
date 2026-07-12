from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from src.config import CATEGORIES, DEFAULT_LABELS_OUT, DEFAULT_METADATA_OUT, DEFAULT_MODEL_OUT, PROJECT_ROOT
from src.dataset.common import normalize_text


API_VERSION = "1.0.0"
MAX_TEXT_CHARS = 500
MODEL_PATH = Path(os.environ.get("SNS_MODEL_PATH", str(DEFAULT_MODEL_OUT)))
LABELS_PATH = Path(os.environ.get("SNS_LABELS_PATH", str(DEFAULT_LABELS_OUT)))
METADATA_PATH = Path(os.environ.get("SNS_METADATA_PATH", str(DEFAULT_METADATA_OUT)))
ARTIFACT_POLICY_PATH = PROJECT_ROOT / "models" / "artifact_policy.json"
WEB_DIR = PROJECT_ROOT / "web"

CATEGORY_DESCRIPTIONS = {
    "Programming": "Software development, code, debugging, APIs, and technical implementation.",
    "Game": "Video games, tabletop games, gameplay, quests, speedruns, and gaming communities.",
    "Music": "Songs, instruments, concerts, playlists, vocals, and music production.",
    "Job hunting": "Applications, resumes, interviews, networking, and career search activity.",
    "Daily life": "Routine personal updates, everyday events, errands, and diary-like posts.",
    "Design": "UI, visual design, typography, layout, branding, and design systems.",
    "Learning": "Studying, courses, practice, exams, tutorials, and skill development.",
    "Food": "Meals, cooking, restaurants, recipes, snacks, and drinks.",
    "Humor": "Jokes, memes, playful observations, and intentionally funny posts.",
    "Trivia": "Facts, quizzes, did-you-know posts, and general knowledge.",
    "Math": "Mathematics, proofs, equations, geometry, algebra, and statistics.",
    "Other": "Unclear, mixed, meta, or out-of-category posts.",
    "Poem": "Poetic, lyrical, or highly figurative short writing.",
    "Anime": "Anime, manga, characters, episodes, and fandom discussion.",
    "Science": "Physics, biology, chemistry, space, research, and scientific ideas.",
    "Sports": "Sports events, athletes, scores, teams, matches, and tournaments.",
    "Movie": "Films, cinema, directors, scenes, trailers, and movie watching.",
    "Hobby": "Recreational activities, collecting, crafts, and personal skill pursuits.",
    "Animal": "Pets, wildlife, animal facts, and animal behavior.",
    "Illust": "Drawing, illustration, sketches, composition, and visual art practice.",
}


class RuntimeSetupError(RuntimeError):
    """Raised when local model artifacts are absent or inconsistent."""


app = FastAPI(
    title="SNS Post Classifier V1",
    description="English SNS post category classifier.",
    version=API_VERSION,
)
app.mount("/static", StaticFiles(directory=WEB_DIR / "static"), name="static")


class PredictRequest(BaseModel):
    text: str = Field(..., max_length=MAX_TEXT_CHARS)
    top_k: int = Field(default=3, ge=1, le=len(CATEGORIES))

    @field_validator("text")
    @classmethod
    def text_must_not_be_empty(cls, value: str) -> str:
        if not normalize_text(value):
            raise ValueError("text must not be empty")
        return value


class PredictionItem(BaseModel):
    label: str
    probability: float


class PredictResponse(BaseModel):
    text: str
    language: str
    model_version: str | None
    api_version: str
    top_k: int
    predictions: list[PredictionItem]
    probability_source: str | None
    uncertainty_enabled: bool
    uncertain: bool | None
    privacy: str


class HealthResponse(BaseModel):
    status: str
    api_version: str
    model_path: str
    labels_loaded: bool
    model_version: str | None = None
    setup_error: str | None = None


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_runtime() -> dict[str, Any]:
    if not MODEL_PATH.exists():
        raise RuntimeSetupError(
            "Model artifact is missing. Expected models/sns_classifier_v1.joblib. "
            "Train locally or download a hash-verified release asset."
        )
    if not LABELS_PATH.exists():
        raise RuntimeSetupError("Labels file is missing. Expected models/labels.json.")
    if not METADATA_PATH.exists():
        raise RuntimeSetupError("Model metadata file is missing. Expected models/model_metadata.json.")

    try:
        bundle = joblib.load(MODEL_PATH)
    except Exception as exc:
        raise RuntimeSetupError("Model artifact could not be loaded. Recreate or re-download it.") from exc

    model = bundle.get("pipeline") if isinstance(bundle, dict) else bundle
    if model is None and isinstance(bundle, dict):
        model = bundle.get("model")
    if model is None:
        raise RuntimeSetupError("Loaded model bundle is missing a pipeline/model entry.")

    labels = _read_json(LABELS_PATH, bundle.get("labels", CATEGORIES) if isinstance(bundle, dict) else CATEGORIES)
    metadata = _read_json(METADATA_PATH, {})
    if labels != CATEGORIES:
        raise RuntimeSetupError("Labels file does not match the canonical Version 1 category order.")
    if not hasattr(model, "predict_proba"):
        raise RuntimeSetupError("Loaded model does not provide probability estimates.")
    return {"model": model, "labels": labels, "metadata": metadata}


def _runtime_or_503() -> dict[str, Any]:
    try:
        return load_runtime()
    except RuntimeSetupError as exc:
        raise HTTPException(status_code=503, detail={"error": "model_unavailable", "message": str(exc)})
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={"error": "model_unavailable", "message": "Model artifacts are unavailable or invalid."},
        ) from exc


@app.get("/", include_in_schema=False)
async def root() -> HTMLResponse:
    return HTMLResponse((WEB_DIR / "index.html").read_text(encoding="utf-8"))


@app.get("/health", response_model=HealthResponse)
async def health() -> dict[str, Any]:
    try:
        runtime = load_runtime()
        return {
            "status": "ok",
            "api_version": API_VERSION,
            "model_path": str(MODEL_PATH),
            "labels_loaded": bool(runtime["labels"]),
            "model_version": runtime["metadata"].get("model_version"),
        }
    except RuntimeSetupError as exc:
        return {
            "status": "unavailable",
            "api_version": API_VERSION,
            "model_path": str(MODEL_PATH),
            "labels_loaded": False,
            "setup_error": str(exc),
        }
    except Exception:
        return {
            "status": "unavailable",
            "api_version": API_VERSION,
            "model_path": str(MODEL_PATH),
            "labels_loaded": False,
            "setup_error": "Model artifacts are unavailable or invalid.",
        }


@app.get("/categories")
async def categories() -> dict[str, Any]:
    return {
        "language": "en",
        "categories": [
            {"label": label, "description": CATEGORY_DESCRIPTIONS[label]}
            for label in CATEGORIES
        ],
    }


@app.get("/model-info")
async def model_info() -> dict[str, Any]:
    runtime = _runtime_or_503()
    metadata = runtime["metadata"]
    artifact_policy = _read_json(ARTIFACT_POLICY_PATH, {})
    return {
        "api_version": API_VERSION,
        "model_version": metadata.get("model_version"),
        "language": metadata.get("language", "en"),
        "selected_model_type": metadata.get("selected_model_type"),
        "supported_labels": metadata.get("supported_labels", runtime["labels"]),
        "probability_source": metadata.get("probability_source"),
        "max_text_chars": MAX_TEXT_CHARS,
        "uncertainty_strategy_status": metadata.get("uncertainty_strategy_status", {"uncertainty_enabled": False}),
        "artifact_policy": {
            "stored_in_git": artifact_policy.get("stored_in_git", False),
            "planned_distribution": artifact_policy.get("planned_distribution"),
            "requires_dataset_license_review": artifact_policy.get("requires_dataset_license_review", True),
        },
        "privacy": "Submitted text is processed in memory by the local application and is not stored.",
    }


@app.post("/predict", response_model=PredictResponse)
async def predict(req: PredictRequest) -> dict[str, Any]:
    runtime = _runtime_or_503()
    model = runtime["model"]
    metadata = runtime["metadata"]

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
        "api_version": API_VERSION,
        "top_k": k,
        "predictions": [
            {"label": label, "probability": float(prob)}
            for label, prob in top
        ],
        "probability_source": metadata.get("probability_source"),
        "uncertainty_enabled": uncertainty_enabled,
        "uncertain": False if not uncertainty_enabled else None,
        "privacy": "Submitted text is processed in memory by the local application and is not stored.",
    }
