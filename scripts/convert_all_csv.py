import csv
import json
from pathlib import Path

def convert_csv_to_json(csv_path, json_path):
    data = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"Converted {csv_path} to {json_path}")

# List of files to convert
files = [
    ("data/processed/posts_en.csv", "data/processed/posts_en.json"),
    ("data/processed/posts.csv", "data/processed/posts.json"),
    ("data/processed/posts_ja.csv", "data/processed/posts_ja.json"),
    ("data/processed/posts_my.csv", "data/processed/posts_my.json"),
    ("data/processed/posts_en_sorted.csv", "data/processed/posts_en_sorted.json"),
    ("data/splits/test.csv", "data/splits/test.json"),
    ("data/splits/train.csv", "data/splits/train.json"),
    ("data/splits/valid.csv", "data/splits/valid.json"),
    ("models/metrics/confusion_matrix.csv", "models/metrics/confusion_matrix.json"),
]

for csv_file, json_file in files:
    csv_path = Path(csv_file)
    json_path = Path(json_file)
    if csv_path.exists():
        convert_csv_to_json(csv_path, json_path)
    else:
        print(f"File {csv_file} does not exist.")