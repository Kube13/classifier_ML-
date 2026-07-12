# src/dataset/split_by_language.py
# Usage:
#   python -m src.dataset.split_by_language --data data/processed/posts_lang.csv

from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="CSV with text,label,lang")
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    if not {"text", "label", "lang"}.issubset(df.columns):
        raise SystemExit("CSV must have columns: text,label,lang")

    out_dir = Path(args.data).parent
    for lang in sorted(df["lang"].dropna().unique()):
        out_path = out_dir / f"posts_{lang}.csv"
        df[df["lang"] == lang].to_csv(out_path, index=False, encoding="utf-8")
        print("✅ wrote", out_path)

if __name__ == "__main__":
    main()
