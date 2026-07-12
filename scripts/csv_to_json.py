import csv
import json
import sys
from pathlib import Path

def csv_to_json(csv_file, json_file):
    data = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    # Convert specific CSV to JSON
    csv_file = Path("data/processed/posts_en.csv")
    json_file = Path("data/processed/posts_en.json")
    
    if not csv_file.exists():
        print(f"CSV file {csv_file} does not exist.")
        sys.exit(1)
    
    print(f"Converting {csv_file} to {json_file}")
    csv_to_json(csv_file, json_file)
    print("Conversion complete.")