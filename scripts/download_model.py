from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import urllib.request
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_POLICY_PATH = PROJECT_ROOT / "models" / "artifact_policy.json"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "models" / "sns_classifier_v1.joblib"
PLACEHOLDER_MARKERS = ("placeholder", "example.com", "<", ">")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_policy(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def is_placeholder_url(url: str) -> bool:
    lowered = url.lower()
    return not url or any(marker in lowered for marker in PLACEHOLDER_MARKERS)


def download_to_temp(url: str, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="sns_model_", suffix=".download", dir=output_dir)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            with urllib.request.urlopen(url, timeout=60) as response:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    f.write(chunk)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    return temp_path


def resolve_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download the V1 model artifact with SHA256 verification.")
    parser.add_argument("--policy", default=str(DEFAULT_POLICY_PATH), help="Artifact policy JSON path.")
    parser.add_argument("--url", default=None, help="Versioned model artifact URL.")
    parser.add_argument("--sha256", default=None, help="Expected SHA256 digest.")
    parser.add_argument("--out", default=str(DEFAULT_OUTPUT_PATH), help="Output joblib path.")
    return parser.parse_args()


def main() -> int:
    args = resolve_args()
    policy = load_policy(Path(args.policy))
    using_policy_url = args.url is None
    url = args.url or str(policy.get("release_asset_url", ""))
    expected_sha = args.sha256 or str(policy.get("expected_sha256", ""))
    output_path = Path(args.out)
    if not output_path.is_absolute():
        output_path = PROJECT_ROOT / output_path

    if is_placeholder_url(url) or (
        using_policy_url and policy.get("release_asset_url_status") == "placeholder_not_published"
    ):
        print("ERROR: Refusing to download from a placeholder or unpublished artifact URL.", file=sys.stderr)
        return 2
    if len(expected_sha) != 64:
        print("ERROR: Expected SHA256 must be provided.", file=sys.stderr)
        return 2

    temp_path = download_to_temp(url, output_path.parent)
    actual_sha = sha256_file(temp_path)
    if actual_sha != expected_sha:
        temp_path.unlink(missing_ok=True)
        print(
            f"ERROR: Artifact SHA256 mismatch. expected={expected_sha} actual={actual_sha}",
            file=sys.stderr,
        )
        return 3

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path.replace(output_path)
    print(f"Downloaded verified artifact to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
