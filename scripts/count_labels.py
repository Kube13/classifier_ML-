#!/usr/bin/env python3
import csv
from collections import Counter
from pathlib import Path
import json

p = Path(__file__).resolve().parents[1] / 'data' / 'processed' / 'posts_en.csv'
if not p.exists():
    raise SystemExit(f'File not found: {p}')

counts = Counter()
with p.open(encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader, None)
    for row in reader:
        if not row or len(row) < 2:
            continue
        label = row[-2] if len(row) >= 2 else ''
        if label == 'label' or not label:
            continue
        counts[label] += 1

out = {'counts': dict(counts)}
print(json.dumps(out, indent=2, ensure_ascii=False))
# write to file for later reference
out_path = Path(__file__).resolve().parents[1] / 'models' / 'posts_en_label_counts.json'
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False))
print('\nWrote counts to', out_path)
