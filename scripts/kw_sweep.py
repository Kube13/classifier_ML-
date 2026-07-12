"""Run kw per-label weight sweep and collect metrics.

Usage: python scripts/kw_sweep.py
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from itertools import product
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "models" / "metrics"
BASELINE_DIR = METRICS / "kw_run"

TARGETS = ["Anime", "Sports", "Game", "Movie", "Music"]

def run_train(music_w: float, sports_w: float, out_name: str):
    kw_weights = f"Game=1.0,Anime=1.0,Music={music_w},Sports={sports_w}"
    cmd = [
        "python", "-m", "src.training.train",
        "--out", out_name,
        "--kw_weight", "0.2",
        "--kw_mode", "count",
        "--kw_weights", kw_weights,
    ]
    print("Running:", " ".join(cmd))
    subprocess.check_call(cmd)

def load_json(p: Path):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def collect_results(run_label: str):
    # read classification report and confusion matrix for tuned logreg
    cr = load_json(METRICS / "classification_report_log_reg_tuned.json")
    cm = load_json(METRICS / "confusion_matrix_log_reg_tuned.json")
    labels = cm.get("labels", [])
    matrix = cm.get("matrix", [])

    res = {
        "run": run_label,
        "macro_f1": cr.get("macro avg", {}).get("f1-score"),
        "weighted_f1": cr.get("weighted avg", {}).get("f1-score"),
        "music_f1": cr.get("Music", {}).get("f1-score"),
        "sports_f1": cr.get("Sports", {}).get("f1-score"),
        "labels": labels,
        "matrix": matrix,
    }

    # compute diagonal counts for targets
    diag = {}
    for t in TARGETS:
        if t in labels:
            i = labels.index(t)
            diag[t] = int(matrix[i][i])
        else:
            diag[t] = None
    res["diag_correct"] = diag

    # compute deltas vs baseline
    base_cm = load_json(BASELINE_DIR / "confusion_matrix_log_reg_tuned.json")
    base_labels = base_cm.get("labels", [])
    base_matrix = base_cm.get("matrix", [])
    deltas = {}
    for t in TARGETS:
        if t in labels and t in base_labels:
            i = labels.index(t)
            j = base_labels.index(t)
            deltas[t] = int(matrix[i][i]) - int(base_matrix[j][j])
        else:
            deltas[t] = None
    res["deltas_vs_baseline"] = deltas

    return res

def main():
    music_vals = [0.2, 0.3, 0.4, 0.5, 0.6]
    sports_vals = [0.4, 0.6, 0.8, 1.0]

    results = []

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = ROOT / "models"
    out_dir.mkdir(parents=True, exist_ok=True)

    idx = 0
    for m, s in product(music_vals, sports_vals):
        idx += 1
        run_name = f"models/sns_clf_kw_sweep_{idx}_{m}_{s}.joblib"
        run_label = f"music={m},sports={s}"
        run_train(m, s, run_name)
        r = collect_results(run_label)
        results.append(r)
        # write partial results
        with open(ROOT / f"kw_sweep_results_{timestamp}.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)

    # final save
    out_file = ROOT / f"kw_sweep_results_{timestamp}.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"Sweep complete; results saved to: {out_file}")

if __name__ == "__main__":
    main()
