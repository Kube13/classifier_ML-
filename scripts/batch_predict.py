# scripts/batch_predict.py
"""Batch predict a small set of phrases and write top-k predictions to CSV.
Usage:
  python scripts/batch_predict.py --model <model_path> --out models/predictions.csv
"""
from __future__ import annotations
import argparse
import csv
import sys
from pathlib import Path
# Ensure project root is on sys.path when running this script directly
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.inference.predict import predict_text

DEFAULT_PHRASES = [
    "I like raman",
    "I love anime",
    "New game release tonight",
    "Great match today",
    "Watched a movie last night",
    "Listening to music",
    "Made ramen for dinner",
    "My cat is cute",
    "This song is amazing",
    "That goal was unbelievable",
    "What a funny joke",
    "I enjoy sketching",
]


def run(phrases, model_path, out_path, topk=5):
    rows = []
    header = ["text"] + [f"label_{i+1}" for i in range(topk)] + [f"score_{i+1}" for i in range(topk)]
    for t in phrases:
        preds = predict_text(t, topk=topk, model_path=model_path)
        labels = [p["label"] for p in preds]
        scores = ["{:.4f}".format(p["score"]) for p in preds]
        # pad
        while len(labels) < topk:
            labels.append("")
            scores.append("")
        rows.append([t] + labels + scores)

    with open(out_path, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="models/sns_clf.joblib")
    ap.add_argument("--out", default="models/predictions_kw_best_verify.csv")
    ap.add_argument("--topk", type=int, default=5)
    ap.add_argument("--phrases", default=None, help="Optional comma-separated phrases to test")
    args = ap.parse_args()

    phrases = DEFAULT_PHRASES
    if args.phrases:
        phrases = [p.strip() for p in args.phrases.split(",") if p.strip()]

    run(phrases, args.model, args.out, topk=args.topk)
