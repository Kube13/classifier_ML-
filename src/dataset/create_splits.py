from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from sklearn.model_selection import train_test_split

from src.config import CATEGORIES, DEFAULT_CLEAN_DATASET, PROJECT_ROOT, SPLITS_DIR
from src.dataset.common import (
    class_counts,
    file_sha256,
    normalize_text,
    read_csv_rows,
    validate_labels,
    validate_required_columns,
    write_csv_rows,
    write_json,
)


DEFAULT_SEED = 42
TRAIN_RATIO = 0.70
VALIDATION_RATIO = 0.15
TEST_RATIO = 0.15


def _subset(rows: list[dict[str, str]], indices: list[int]) -> list[dict[str, str]]:
    return [rows[i] for i in indices]


def _stable_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _split_counts(rows: list[dict[str, str]]) -> dict[str, dict[str, int]]:
    return {
        "class_counts": class_counts(rows),
        "row_count": len(rows),
    }


def _ensure_all_labels(split_name: str, rows: list[dict[str, str]]) -> None:
    present = {row["label"] for row in rows}
    missing = [label for label in CATEGORIES if label not in present]
    if missing:
        raise ValueError(f"{split_name} split is missing label(s): {', '.join(missing)}")


def _text_set(rows: list[dict[str, str]]) -> set[str]:
    return {normalize_text(row["text"]) for row in rows}


def _ensure_no_overlap(train_rows: list[dict[str, str]], validation_rows: list[dict[str, str]], test_rows: list[dict[str, str]]) -> dict[str, int]:
    train_texts = _text_set(train_rows)
    validation_texts = _text_set(validation_rows)
    test_texts = _text_set(test_rows)
    overlaps = {
        "train_vs_validation": len(train_texts & validation_texts),
        "train_vs_test": len(train_texts & test_texts),
        "validation_vs_test": len(validation_texts & test_texts),
    }
    bad = {name: count for name, count in overlaps.items() if count}
    if bad:
        raise ValueError(f"Split text overlap detected: {bad}")
    return overlaps


def create_splits(data_path: Path, out_dir: Path = SPLITS_DIR, seed: int = DEFAULT_SEED) -> dict[str, object]:
    fieldnames, rows = read_csv_rows(data_path)
    validate_required_columns(fieldnames)
    validate_labels(row["label"] for row in rows)

    labels = [row["label"] for row in rows]
    label_counts = Counter(labels)
    too_small = sorted(label for label, count in label_counts.items() if count < 3)
    if too_small:
        raise ValueError(
            "Cannot create train/validation/test splits with every label represented; "
            f"labels with fewer than 3 rows: {', '.join(too_small)}"
        )

    indices = list(range(len(rows)))
    train_indices, temp_indices = train_test_split(
        indices,
        test_size=VALIDATION_RATIO + TEST_RATIO,
        random_state=seed,
        shuffle=True,
        stratify=labels,
    )

    temp_labels = [labels[i] for i in temp_indices]
    validation_indices, test_indices = train_test_split(
        temp_indices,
        test_size=TEST_RATIO / (VALIDATION_RATIO + TEST_RATIO),
        random_state=seed,
        shuffle=True,
        stratify=temp_labels,
    )

    train_rows = _subset(rows, train_indices)
    validation_rows = _subset(rows, validation_indices)
    test_rows = _subset(rows, test_indices)

    _ensure_all_labels("train", train_rows)
    _ensure_all_labels("validation", validation_rows)
    _ensure_all_labels("test", test_rows)
    overlaps = _ensure_no_overlap(train_rows, validation_rows, test_rows)

    out_dir.mkdir(parents=True, exist_ok=True)
    train_path = out_dir / "train.csv"
    validation_path = out_dir / "validation.csv"
    test_path = out_dir / "test.csv"

    write_csv_rows(train_path, fieldnames, train_rows)
    write_csv_rows(validation_path, fieldnames, validation_rows)
    write_csv_rows(test_path, fieldnames, test_rows)

    prepare_manifest_path = data_path.with_name(f"{data_path.stem}_manifest.json")
    source_hash = file_sha256(data_path)
    if prepare_manifest_path.exists():
        import json

        prepare_manifest = json.loads(prepare_manifest_path.read_text(encoding="utf-8"))
        source_hash = prepare_manifest.get("source_sha256", source_hash)

    manifest = {
        "cleaned_dataset": _stable_path(data_path),
        "source_hash": source_hash,
        "cleaned_dataset_hash": file_sha256(data_path),
        "seed": seed,
        "requested_ratios": {
            "train": TRAIN_RATIO,
            "validation": VALIDATION_RATIO,
            "test": TEST_RATIO,
        },
        "actual_ratios": {
            "train": len(train_rows) / len(rows),
            "validation": len(validation_rows) / len(rows),
            "test": len(test_rows) / len(rows),
        },
        "splits": {
            "train": {"path": _stable_path(train_path), **_split_counts(train_rows), "sha256": file_sha256(train_path)},
            "validation": {"path": _stable_path(validation_path), **_split_counts(validation_rows), "sha256": file_sha256(validation_path)},
            "test": {"path": _stable_path(test_path), **_split_counts(test_rows), "sha256": file_sha256(test_path)},
        },
        "overlap_counts": overlaps,
    }

    manifest_path = out_dir / "split_manifest.json"
    write_json(manifest_path, manifest)
    manifest["manifest_sha256"] = file_sha256(manifest_path)
    return manifest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create deterministic persisted dataset splits.")
    parser.add_argument("--data", default=str(DEFAULT_CLEAN_DATASET), help="Cleaned CSV input path.")
    parser.add_argument("--out-dir", default=str(SPLITS_DIR), help="Directory for split CSVs and manifest.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    manifest = create_splits(Path(args.data), Path(args.out_dir), args.seed)
    total = sum(split["row_count"] for split in manifest["splits"].values())
    print(f"Total rows split: {total}")
    for name, split in manifest["splits"].items():
        ratio = manifest["actual_ratios"][name]
        print(f"{name}: {split['row_count']} rows ({ratio:.4f})")
    print("Overlap counts:", manifest["overlap_counts"])


if __name__ == "__main__":
    main()
