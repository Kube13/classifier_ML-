from __future__ import annotations

import csv
from pathlib import Path

import pytest

from src.dataset.prepare import prepare_dataset
from conftest import synthetic_rows, write_csv


def test_canonical_csv_validation(sample_csv: Path, tmp_path: Path):
    out = tmp_path / "clean.csv"
    manifest = prepare_dataset(sample_csv, out)

    assert manifest["original_row_count"] == 200
    assert manifest["cleaned_row_count"] == 200
    assert manifest["rows_removed_exact_duplicates"] == 0
    assert out.exists()


def test_empty_text_rejection(tmp_path: Path):
    path = write_csv(tmp_path / "bad.csv", [{"text": "   ", "label": "Food", "source": "test"}])

    with pytest.raises(ValueError, match="Empty text"):
        prepare_dataset(path, tmp_path / "clean.csv")


def test_empty_label_rejection(tmp_path: Path):
    path = write_csv(tmp_path / "bad_label.csv", [{"text": "fresh sandwich notes", "label": "   ", "source": "test"}])

    with pytest.raises(ValueError, match="Empty label"):
        prepare_dataset(path, tmp_path / "clean.csv")


def test_conflicting_label_detection(tmp_path: Path):
    rows = [
        {"text": "same text", "label": "Food", "source": "test"},
        {"text": "same   text", "label": "Sports", "source": "test"},
    ]
    path = write_csv(tmp_path / "conflict.csv", rows)

    with pytest.raises(ValueError, match="Conflicting labels"):
        prepare_dataset(path, tmp_path / "clean.csv")


def test_exact_deduplication(tmp_path: Path):
    rows = synthetic_rows(1)
    rows.append(dict(rows[0]))
    rows.append({"text": "  " + rows[1]["text"].replace(" ", "   ") + "  ", "label": rows[1]["label"], "source": "dup"})
    path = write_csv(tmp_path / "dups.csv", rows)
    out = tmp_path / "clean.csv"

    manifest = prepare_dataset(path, out)

    assert manifest["original_row_count"] == len(rows)
    assert manifest["cleaned_row_count"] == 20
    assert manifest["rows_removed_exact_duplicates"] == 2
    with out.open(newline="", encoding="utf-8") as f:
        cleaned = list(csv.DictReader(f))
    assert len(cleaned) == 20
