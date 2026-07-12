from __future__ import annotations

import csv
from pathlib import Path

import pytest

from src.config import CATEGORIES


LABEL_TERMS = {
    "Programming": "python code api",
    "Game": "game quest controller",
    "Music": "music guitar concert",
    "Job hunting": "resume interview career",
    "Daily life": "morning routine errand",
    "Design": "layout color typography",
    "Learning": "study lesson notes",
    "Food": "ramen pasta kitchen",
    "Humor": "joke laugh silly",
    "Trivia": "fact quiz knowledge",
    "Math": "algebra theorem equation",
    "Other": "misc unclear mixed",
    "Poem": "poem verse moon",
    "Anime": "anime manga episode",
    "Science": "science physics lab",
    "Sports": "soccer match score",
    "Movie": "movie cinema actor",
    "Hobby": "hobby craft model",
    "Animal": "cat dog pet",
    "Illust": "sketch drawing canvas",
}


def synthetic_rows(rows_per_label: int = 10) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for label in CATEGORIES:
        terms = LABEL_TERMS[label]
        for i in range(rows_per_label):
            rows.append({
                "text": f"{terms} sample {i}",
                "label": label,
                "source": "test_synthetic",
            })
    return rows


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str] | None = None) -> Path:
    fieldnames = fieldnames or ["text", "label", "source"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in fieldnames})
    return path


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    return write_csv(tmp_path / "posts.csv", synthetic_rows(10))
