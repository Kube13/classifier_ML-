from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Iterable

from src.config import CATEGORIES


REPEATED_WHITESPACE = re.compile(r"\s+")
REQUIRED_COLUMNS = ("text", "label")


def normalize_text(value: object) -> str:
    return REPEATED_WHITESPACE.sub(" ", "" if value is None else str(value)).strip()


def normalize_label(value: object) -> str:
    return REPEATED_WHITESPACE.sub(" ", "" if value is None else str(value)).strip()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def write_csv_rows(path: Path, fieldnames: Iterable[str], rows: Iterable[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(fieldnames), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in writer.fieldnames})


def write_json(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True), encoding="utf-8")


def validate_required_columns(fieldnames: list[str]) -> None:
    missing = [name for name in REQUIRED_COLUMNS if name not in fieldnames]
    if missing:
        raise ValueError(f"CSV missing required column(s): {', '.join(missing)}")


def validate_labels(labels: Iterable[str]) -> None:
    unknown = sorted(set(labels) - set(CATEGORIES))
    if unknown:
        raise ValueError(f"Unknown label(s): {', '.join(unknown)}")


def class_counts(rows: Iterable[dict[str, object]]) -> dict[str, int]:
    counts = Counter(str(row["label"]) for row in rows)
    return {label: int(counts.get(label, 0)) for label in CATEGORIES}
