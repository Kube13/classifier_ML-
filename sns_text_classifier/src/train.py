from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.pipeline import Pipeline


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_path = base_dir / "data" / "sample_posts.csv"
    model_path = base_dir / "models" / "text_classifier.joblib"

    df = pd.read_csv(data_path)
    X = df["text"]
    y = df["label"]

    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer()),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )

    model.fit(X, y)

    y_pred = model.predict(X)
    print(classification_report(y, y_pred))

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)

    print(f"Trained on {len(df)} samples")
    print(f"Saved model to: {model_path}")


if __name__ == "__main__":
    main()
