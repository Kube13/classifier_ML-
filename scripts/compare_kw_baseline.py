import json
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
metrics = ROOT / "models" / "metrics"

def load_cm(p: Path):
    return json.load(open(p, "r", encoding="utf-8"))

kw_dir = metrics / "kw_run"
base_cm_path = kw_dir / "confusion_matrix_log_reg_tuned.json"
kw_cm_path = metrics / "confusion_matrix_log_reg_tuned.json"

if not base_cm_path.exists() or not kw_cm_path.exists():
    print("Missing confusion matrix files for comparison. Ensure both runs exist.")
    raise SystemExit(1)

base = load_cm(base_cm_path)
kw = load_cm(kw_cm_path)

labels = base.get("labels", [])
bm = np.array(base.get("matrix", []))
km = np.array(kw.get("matrix", []))

targets = ["Anime", "Sports", "Game", "Movie", "Music"]
print("Label | correct(before) -> correct(after) | delta")
for t in targets:
    if t not in labels:
        print(f"{t}: not in labels")
        continue
    i = labels.index(t)
    before = int(bm[i, i])
    after = int(km[i, i])
    print(f"{t}: {before} -> {after} | {after - before:+d}")
