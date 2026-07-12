# SNS Post Classifier

Version 1 is an English short-text classifier for assigning social-media-style posts to one of 20 content categories.

## Version 1 Scope

- English only.
- 20 canonical content categories.
- Word-level and character-level TF-IDF n-gram features.
- Logistic Regression versus calibrated Linear SVM model comparison.
- Winner selected by validation macro F1.
- Final held-out test metrics generated only after model selection.
- Joblib-packaged inference pipeline.
- FastAPI inference with top-k predictions.
- Reproducible persisted train, validation, and test splits.

Out of scope for Version 1: multilingual classification, emotion classification, Transformers, LLMs, automatic retraining, React frontend, batch CSV inference, and user-feedback storage.

## Categories

```text
Programming, Game, Music, Job hunting, Daily life, Design, Learning,
Food, Humor, Trivia, Math, Other, Poem, Anime, Science, Sports,
Movie, Hobby, Animal, Illust
```

## Local Setup

```text
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On WSL or Linux shells, activate with:

```text
source .venv/bin/activate
```

## Canonical Workflow

```text
python -m src.dataset.prepare --data data/processed/posts_en.csv
python -m src.dataset.create_splits --data data/processed/posts_en_clean.csv
python -m src.training.train --config configs/v1_english.yaml
python -m pytest
python -m uvicorn api.main:app --reload
```

The canonical training input is `data/processed/posts_en.csv`. The legacy JSON dataset is not used by default.

## Data And Splits

Dataset details, cleaning rules, provenance status, and redistribution limitations are documented in `data/README.md`.

Current verified counts:

- Original rows: 2,110
- Deduplicated rows: 1,868
- Exact duplicate rows removed: 242
- Train rows: 1,307
- Validation rows: 280
- Test rows: 281

Splitting occurs after exact duplicate removal with seed 42 and stratification by label. The same normalized text is not allowed to appear in more than one split.

## Model Reports

Training writes:

- `reports/model_comparison.json`
- `reports/model_comparison.md`
- `reports/test_metrics.json`
- `reports/classification_report.md`
- `reports/confusion_matrix.png`
- `reports/error_analysis.md`
- `models/sns_classifier_v1.joblib`
- `models/model_metadata.json`
- `models/labels.json`

Use the generated reports for actual validation and test metrics. Do not make production-grade or public benchmark claims from this repository without reviewing the dataset provenance and limitations.

## API

Run locally:

```text
python -m uvicorn api.main:app --reload
```

Endpoints:

- `GET /health`
- `GET /categories`
- `GET /model-info`
- `POST /predict`

Example request:

```json
{
  "text": "I finished building my React portfolio",
  "top_k": 3
}
```

The API returns top predictions with probabilities from the fitted model. Uncertainty thresholding is disabled in this checkpoint because no defensible threshold has been established.
