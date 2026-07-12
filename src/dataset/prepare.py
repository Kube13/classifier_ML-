from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from src.config import CATEGORIES, DEFAULT_CLEAN_DATASET, DEFAULT_DATASET, PROJECT_ROOT
from src.dataset.common import (
    class_counts,
    file_sha256,
    normalize_label,
    normalize_text,
    read_csv_rows,
    validate_labels,
    validate_required_columns,
    write_csv_rows,
    write_json,
)


def _stable_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def prepare_dataset(data_path: Path, out_path: Path = DEFAULT_CLEAN_DATASET) -> dict[str, object]:
    fieldnames, rows = read_csv_rows(data_path)
    validate_required_columns(fieldnames)

    output_columns = ["text", "label"] + [name for name in fieldnames if name not in {"text", "label"}]
    normalized_rows: list[dict[str, object]] = []

    for idx, row in enumerate(rows, start=2):
        text = normalize_text(row.get("text"))
        label = normalize_label(row.get("label"))

        if not text:
            raise ValueError(f"Empty text at row {idx}")
        if not label:
            raise ValueError(f"Empty label at row {idx}")

        cleaned = {key: row.get(key, "") for key in output_columns}
        cleaned["text"] = text
        cleaned["label"] = label
        normalized_rows.append(cleaned)

    validate_labels(row["label"] for row in normalized_rows)

    labels_by_text: dict[str, set[str]] = defaultdict(set)
    for row in normalized_rows:
        labels_by_text[str(row["text"])].add(str(row["label"]))
    conflicts = {
        text: sorted(labels)
        for text, labels in labels_by_text.items()
        if len(labels) > 1
    }
    if conflicts:
        examples = "; ".join(
            f"{text!r}: {labels}" for text, labels in list(sorted(conflicts.items()))[:5]
        )
        raise ValueError(f"Conflicting labels for identical normalized text: {examples}")

    seen: set[tuple[str, str]] = set()
    cleaned_rows: list[dict[str, object]] = []
    for row in normalized_rows:
        key = (str(row["text"]), str(row["label"]))
        if key in seen:
            continue
        seen.add(key)
        cleaned_rows.append(row)

    write_csv_rows(out_path, output_columns, cleaned_rows)

    manifest = {
        "canonical_source": _stable_path(data_path),
        "cleaned_output": _stable_path(out_path),
        "required_columns": ["text", "label"],
        "optional_columns_preserved": [name for name in output_columns if name not in {"text", "label"}],
        "supported_labels": CATEGORIES,
        "source_sha256": file_sha256(data_path),
        "cleaned_sha256": file_sha256(out_path),
        "original_row_count": len(rows),
        "cleaned_row_count": len(cleaned_rows),
        "rows_removed_exact_duplicates": len(rows) - len(cleaned_rows),
        "conflicting_text_count": 0,
        "class_distribution": class_counts(cleaned_rows),
        "cleaning_rules": [
            "Require text and label columns.",
            "Reject null or empty text.",
            "Reject null or empty label.",
            "Normalize leading, trailing, and repeated whitespace in text and label.",
            "Preserve original wording other than whitespace normalization.",
            "Reject text assigned to multiple labels after normalization.",
            "Remove exact duplicate normalized text-label rows, keeping the first row.",
        ],
    }

    manifest_path = out_path.with_name(f"{out_path.stem}_manifest.json")
    write_json(manifest_path, manifest)
    return manifest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare the canonical English SNS dataset.")
    parser.add_argument("--data", default=str(DEFAULT_DATASET), help="Canonical CSV input path.")
    parser.add_argument("--out", default=str(DEFAULT_CLEAN_DATASET), help="Cleaned CSV output path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    manifest = prepare_dataset(Path(args.data), Path(args.out))
    print(f"Source rows: {manifest['original_row_count']}")
    print(f"Cleaned rows: {manifest['cleaned_row_count']}")
    print(f"Rows removed as exact duplicates: {manifest['rows_removed_exact_duplicates']}")
    print("Class distribution:")
    for label, count in manifest["class_distribution"].items():
        print(f"  {label}: {count}")


if __name__ == "__main__":
    main()
