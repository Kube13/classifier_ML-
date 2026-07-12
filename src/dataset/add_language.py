# src/dataset/add_language.py
# Usage:
#   python -m src.dataset.add_language --in data/processed/posts.csv --out data/processed/posts_lang.csv

from __future__ import annotations
import argparse
import pandas as pd
import regex as re  # better Unicode handling than re

# Unicode ranges
RE_MY = re.compile(r"[\p{Script=Myanmar}]")
RE_JA = re.compile(r"[\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Han}]")
RE_LATIN = re.compile(r"[A-Za-z]")

def detect_lang(text: str) -> str:
    t = str(text)
    if RE_MY.search(t):
        return "my"
    if RE_JA.search(t):
        return "ja"
    if RE_LATIN.search(t):
        return "en"
    # fallback: unknown -> en (or "unk")
    return "en"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    args = ap.parse_args()

    df = pd.read_csv(args.inp)
    if "text" not in df.columns or "label" not in df.columns:
        raise SystemExit("CSV must have columns: text,label")

    df["lang"] = df["text"].apply(detect_lang)
    df.to_csv(args.out, index=False, encoding="utf-8")
    print("✅ Saved:", args.out)
    print(df["lang"].value_counts())

if __name__ == "__main__":
    main()
