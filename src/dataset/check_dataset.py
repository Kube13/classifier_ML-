# src/dataset/check_dataset.py
# Usage:
#   python -m src.dataset.check_dataset --data data/processed/posts_starter.csv

from __future__ import annotations
import argparse
import pandas as pd
from src.config import CATEGORIES

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="CSV with columns: text,label")
    args = ap.parse_args()

    df = pd.read_csv(args.data)

    if "text" not in df.columns or "label" not in df.columns:
        raise SystemExit("❌ CSV must contain columns: text,label")

    df = df.dropna(subset=["text", "label"]).copy()
    df["text"] = df["text"].astype(str).str.strip()
    df["label"] = df["label"].astype(str).str.strip()

    empty = (df["text"].str.len() == 0).sum()
    if empty:
        print(f"❌ Empty text rows: {empty}")
    else:
        print("✅ No empty text rows")

    unknown = sorted(set(df["label"]) - set(CATEGORIES))
    if unknown:
        print("\n❌ Unknown labels found (typos/new labels):")
        for u in unknown:
            print("  -", u)
    else:
        print("✅ All labels match your category list")

    print("\n=== Counts per label ===")
    print(df["label"].value_counts())

    dups = df.duplicated(subset=["text", "label"]).sum()
    print(f"\nDuplicate rows (same text+label): {dups}")

    print(f"\nTotal rows: {len(df)}")
    print(f"Unique labels used: {df['label'].nunique()} / {len(CATEGORIES)}")

if __name__ == "__main__":
    main()
