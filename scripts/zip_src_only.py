"""Create a zip containing only the src/ folder, excluding build artifacts."""
from __future__ import annotations

import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

# Exclusion rules
EXCLUDED_NAMES = {"__pycache__", ".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc"}


def should_exclude(path: Path) -> bool:
    """Return True if the path or any of its parts should be excluded."""
    if path.name in EXCLUDED_NAMES or path.suffix in EXCLUDED_SUFFIXES:
        return True
    return any(part in EXCLUDED_NAMES for part in path.parts)


def build_zip(output_path: Path, project_root: Path) -> None:
    src_dir = project_root / "src"
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Expected src directory at {src_dir}")

    if output_path.exists():
        output_path.unlink()

    with ZipFile(output_path, "w", compression=ZIP_DEFLATED) as zf:
        for path in src_dir.rglob("*"):
            if should_exclude(path):
                continue
            if path.is_dir():
                continue  # directories implied by file entries
            arcname = path.relative_to(project_root)
            zf.write(path, arcname)


def summarize_zip(zip_path: Path) -> tuple[float, list[str]]:
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    with ZipFile(zip_path) as zf:
        top_entries = {name.split("/")[0] + "/" for name in zf.namelist() if name}
    return size_mb, sorted(top_entries)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Zip only the src/ folder")
    parser.add_argument(
        "--output",
        default="src_only.zip",
        help="Output zip file path (default: src_only.zip)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_root = Path(__file__).resolve().parents[1]
    output_path = project_root / args.output

    build_zip(output_path, project_root)
    size_mb, top_entries = summarize_zip(output_path)

    print(f"Zip file: {output_path}")
    print(f"Size: {size_mb:.2f} MB")
    print("Top-level entries:")
    for entry in top_entries:
        print(f"  - {entry}")


if __name__ == "__main__":
    main()
