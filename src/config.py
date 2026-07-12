# src/config.py
from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
SPLITS_DIR = DATA_DIR / "splits"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"

DEFAULT_DATASET = PROCESSED_DIR / "posts_en.csv"
DEFAULT_CLEAN_DATASET = PROCESSED_DIR / "posts_en_clean.csv"
DEFAULT_MODEL_OUT = MODELS_DIR / "sns_classifier_v1.joblib"
DEFAULT_LABELS_OUT = MODELS_DIR / "labels.json"
DEFAULT_METADATA_OUT = MODELS_DIR / "model_metadata.json"

CATEGORIES = [
    "Programming", "Game", "Music", "Job hunting", "Daily life", "Design", "Learning",
    "Food", "Humor", "Trivia", "Math", "Other", "Poem", "Anime", "Science", "Sports",
    "Movie", "Hobby", "Animal", "Illust",
]
