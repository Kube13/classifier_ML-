# scripts/scaffold.py
from __future__ import annotations
from pathlib import Path

FILES = {
"requirements.txt": """pandas>=2.0.0
scikit-learn>=1.3.0
joblib>=1.3.0
""",
".gitignore": """# Python
__pycache__/
*.pyc
*.pyo
*.pyd
*.pkl
*.joblib

# Environments
.venv/
venv/
.env

# OS / Editor
.DS_Store
Thumbs.db
.vscode/
.idea/

# Data & models (decide what to keep)
models/
data/splits/
data/raw/

# Logs
*.log
""",
"src/config.py": """from __future__ import annotations
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
METRICS_DIR = MODELS_DIR / "metrics"

DEFAULT_DATASET = PROCESSED_DIR / "posts_starter.csv"
DEFAULT_MODEL_OUT = MODELS_DIR / "sns_clf.joblib"

CATEGORIES = [
    "Programming", "Game", "Music", "Job hunting", "Daily life", "Design", "Learning",
    "Food", "Humor", "Trivia", "Math", "Other", "Poem", "Anime", "Science", "Sports",
    "Movie", "Hobby", "Animal", "Illust"
]
""",
"src/dataset/check_dataset.py": """from __future__ import annotations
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
    print("✅ No empty text rows" if empty == 0 else f"❌ Empty text rows: {empty}")

    unknown = sorted(set(df["label"]) - set(CATEGORIES))
    if unknown:
        print("\\n❌ Unknown labels found (typos/new labels):")
        for u in unknown:
            print("  -", u)
    else:
        print("✅ All labels match your category list")

    print("\\n=== Counts per label ===")
    print(df["label"].value_counts())

    dups = df.duplicated(subset=["text", "label"]).sum()
    print(f"\\nDuplicate rows (same text+label): {dups}")

    print(f"\\nTotal rows: {len(df)}")
    print(f"Unique labels used: {df['label'].nunique()} / {len(CATEGORIES)}")

if __name__ == "__main__":
    main()
""",
"src/training/train.py": """from __future__ import annotations

import argparse
from pathlib import Path
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import classification_report, confusion_matrix

from src.config import CATEGORIES, METRICS_DIR

def build_pipeline() -> Pipeline:
    word_vec = TfidfVectorizer(
        analyzer="word",
        ngram_range=(1, 2),
        min_df=2,
        max_features=250_000,
        lowercase=False,
    )
    char_vec = TfidfVectorizer(
        analyzer="char",
        ngram_range=(3, 5),
        min_df=2,
        max_features=300_000
    )
    features = FeatureUnion([
        ("word_tfidf", word_vec),
        ("char_tfidf", char_vec),
    ])
    clf = SGDClassifier(
        loss="log_loss",
        penalty="l2",
        alpha=1e-5,
        max_iter=2000,
        n_jobs=-1,
        random_state=42
    )
    return Pipeline([("features", features), ("clf", clf)])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="CSV with columns: text,label")
    ap.add_argument("--out", default="models/sns_clf.joblib")
    ap.add_argument("--test_size", type=float, default=0.2)
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    if "text" not in df.columns or "label" not in df.columns:
        raise ValueError("CSV must have columns: text,label")

    df = df.dropna(subset=["text", "label"]).copy()
    df["text"] = df["text"].astype(str)
    df["label"] = df["label"].astype(str).str.strip()

    df = df[df["label"].isin(CATEGORIES)].copy()
    if len(df) < 50:
        raise ValueError("Not enough rows after filtering labels. Add more labeled data.")

    strat = df["label"] if df["label"].nunique() > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["label"],
        test_size=args.test_size,
        random_state=42,
        stratify=strat
    )

    pipe = build_pipeline()
    pipe.fit(X_train, y_train)

    preds = pipe.predict(X_test)
    report = classification_report(y_test, preds, digits=4)
    print("\\n=== Classification report ===\\n")
    print(report)

    labels_sorted = sorted(df["label"].unique())
    cm = confusion_matrix(y_test, preds, labels=labels_sorted)

    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    (METRICS_DIR / "classification_report.txt").write_text(report, encoding="utf-8")

    import csv
    with open(METRICS_DIR / "confusion_matrix.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["label"] + labels_sorted)
        for i, row in enumerate(cm):
            w.writerow([labels_sorted[i]] + list(row))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": pipe, "labels": CATEGORIES}, out_path)

    print(f"\\n✅ Saved model to: {out_path.resolve()}")
    print(f"✅ Saved metrics to: {METRICS_DIR.resolve()}")

if __name__ == "__main__":
    main()
""",
"src/inference/predict.py": """from __future__ import annotations
import argparse
import joblib

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="models/sns_clf.joblib")
    ap.add_argument("--text", required=True)
    args = ap.parse_args()

    bundle = joblib.load(args.model)
    model = bundle["model"]

    pred = model.predict([args.text])[0]
    print("Text:", args.text)
    print("Pred:", pred)

    if hasattr(model, "predict_proba"):
        probs = model.predict_proba([args.text])[0]
        classes = model.classes_
        top5 = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)[:5]
        print("\\nTop-5:")
        for c, p in top5:
            print(f"  {c:12s}  {p:.4f}")

if __name__ == "__main__":
    main()
""",
}

DIRS = [
    "data/raw",
    "data/processed",
    "models/metrics",
    "src/dataset",
    "src/training",
    "src/inference",
    "scripts",
]

def touch_init(path: Path):
    if not path.exists():
        path.write_text("", encoding="utf-8")

def main():
    root = Path(".").resolve()

    for d in DIRS:
        (root / d).mkdir(parents=True, exist_ok=True)

    # __init__.py
    touch_init(root / "src" / "__init__.py")
    touch_init(root / "src" / "dataset" / "__init__.py")
    touch_init(root / "src" / "training" / "__init__.py")
    touch_init(root / "src" / "inference" / "__init__.py")

    for rel, content in FILES.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    (root / "README.md").write_text(
        "# SNS Text Classifier\\n\\nBaseline: TF-IDF (word+char) + SGDClassifier\\n",
        encoding="utf-8"
    )

    print("✅ Scaffold complete.")
    print("Next:")
    print("1) Put posts_starter.csv into data/processed/")
    print("2) pip install -r requirements.txt")
    print("3) python -m src.training.train --data data/processed/posts_starter.csv")

if __name__ == "__main__":
    main()
