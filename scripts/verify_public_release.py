from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROHIBITED_EXACT = {
    "data/processed/posts_en.csv",
    "data/processed/posts_en_clean.csv",
    "data/processed/posts_en_clean_manifest.json",
    "data/splits/train.csv",
    "data/splits/validation.csv",
    "data/splits/test.csv",
    "reports/V1_REPOSITORY_AUDIT.md",
}

PROHIBITED_PREFIXES = (
    ".venv/",
    ".pytest_cache/",
    ".vscode/",
    ".idea/",
    "models/legacy/",
)

PROHIBITED_SUFFIXES = (
    ".pyc",
    ".pyo",
    ".log",
    ".tmp",
)

PRIVATE_PATH_PATTERNS = (
    re.compile(r"/mnt/[a-z]/", re.IGNORECASE),
    re.compile(r"\b[A-Z]:\\"),
    re.compile(r"Users[\\/]+Helios", re.IGNORECASE),
)

UNSANITIZED_REPORT_PATTERNS = (
    re.compile(r"^-\s+true `[^`]+`, predicted `[^`]+`, probability `[^`]+`:\s+(?!\[redacted)", re.MULTILINE),
)


def _git(args: list[str]) -> list[str]:
    result = subprocess.run(
        ["git", *args],
        cwd=PROJECT_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def tracked_files() -> list[str]:
    return _git(["ls-files"])


def staged_added_or_modified_files() -> list[str]:
    return _git(["diff", "--cached", "--name-only", "--diff-filter=ACMR"])


def untracked_public_candidate_files() -> list[str]:
    return _git(["ls-files", "--others", "--exclude-standard"])


def is_prohibited_path(path: str) -> bool:
    normalized = path.replace("\\", "/")
    return (
        normalized in PROHIBITED_EXACT
        or any(normalized.startswith(prefix) for prefix in PROHIBITED_PREFIXES)
        or normalized.endswith(PROHIBITED_SUFFIXES)
        or normalized.endswith(".joblib")
    )


def public_path_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        candidate = PROJECT_ROOT / path
        if candidate.is_file() and candidate.stat().st_size <= 2_000_000:
            files.append(candidate)
    return files


def find_private_path_mentions(paths: list[str]) -> list[str]:
    violations: list[str] = []
    for file_path in public_path_files(paths):
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        for pattern in PRIVATE_PATH_PATTERNS:
            if pattern.search(text):
                violations.append(str(file_path.relative_to(PROJECT_ROOT)))
                break
    return violations


def find_unsanitized_reports(paths: list[str]) -> list[str]:
    violations: list[str] = []
    for report in ("reports/error_analysis.md",):
        if report not in paths:
            continue
        text = (PROJECT_ROOT / report).read_text(encoding="utf-8", errors="ignore")
        if any(pattern.search(text) for pattern in UNSANITIZED_REPORT_PATTERNS):
            violations.append(report)
    return violations


def verify() -> list[str]:
    violations: list[str] = []
    tracked = tracked_files()
    staged = staged_added_or_modified_files()
    untracked = untracked_public_candidate_files()
    candidate_files = sorted(set(tracked + staged + untracked))

    prohibited_tracked = sorted(path for path in tracked if is_prohibited_path(path))
    prohibited_staged = sorted(path for path in staged if is_prohibited_path(path))
    prohibited_untracked = sorted(path for path in untracked if is_prohibited_path(path))
    private_mentions = sorted(set(find_private_path_mentions(candidate_files)))
    unsanitized_reports = find_unsanitized_reports(candidate_files)

    if prohibited_tracked:
        violations.append("Prohibited tracked files: " + ", ".join(prohibited_tracked))
    if prohibited_staged:
        violations.append("Prohibited staged files: " + ", ".join(prohibited_staged))
    if prohibited_untracked:
        violations.append("Prohibited untracked public candidate files: " + ", ".join(prohibited_untracked))
    if private_mentions:
        violations.append("Private local path mentions: " + ", ".join(private_mentions))
    if unsanitized_reports:
        violations.append("Unsanitized report examples: " + ", ".join(unsanitized_reports))

    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify public-release file safety.")
    parser.parse_args()
    violations = verify()
    if violations:
        for violation in violations:
            print(f"ERROR: {violation}", file=sys.stderr)
        return 1
    print("Public-release file safety checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
