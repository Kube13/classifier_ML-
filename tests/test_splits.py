from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

from src.config import CATEGORIES
from src.dataset.create_splits import create_splits
from src.dataset.prepare import prepare_dataset


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def test_deterministic_split_reproduction(sample_csv: Path, tmp_path: Path):
    clean = tmp_path / "clean.csv"
    prepare_dataset(sample_csv, clean)
    out_dir = tmp_path / "splits"

    create_splits(clean, out_dir)
    first = {name: _hash(out_dir / name) for name in ["train.csv", "validation.csv", "test.csv", "split_manifest.json"]}
    create_splits(clean, out_dir)
    second = {name: _hash(out_dir / name) for name in ["train.csv", "validation.csv", "test.csv", "split_manifest.json"]}

    assert first == second


def test_split_overlap_and_label_coverage(sample_csv: Path, tmp_path: Path):
    clean = tmp_path / "clean.csv"
    prepare_dataset(sample_csv, clean)
    out_dir = tmp_path / "splits"
    create_splits(clean, out_dir)

    split_rows = {
        "train": _rows(out_dir / "train.csv"),
        "validation": _rows(out_dir / "validation.csv"),
        "test": _rows(out_dir / "test.csv"),
    }
    for rows in split_rows.values():
        labels = {row["label"] for row in rows}
        assert labels == set(CATEGORIES)

    text_sets = {name: {_norm(row["text"]) for row in rows} for name, rows in split_rows.items()}
    assert text_sets["train"].isdisjoint(text_sets["validation"])
    assert text_sets["train"].isdisjoint(text_sets["test"])
    assert text_sets["validation"].isdisjoint(text_sets["test"])

    manifest = json.loads((out_dir / "split_manifest.json").read_text(encoding="utf-8"))
    assert manifest["seed"] == 42
    assert manifest["source_hash"]
    assert manifest["cleaned_dataset_hash"]
    assert manifest["overlap_counts"] == {
        "train_vs_test": 0,
        "train_vs_validation": 0,
        "validation_vs_test": 0,
    }
