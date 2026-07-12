# SNS Post Classifier

English social-media post classifier for assigning one short post to one of 20 predefined content categories.

## Version 1 Status

Version 1 is a reproducible baseline, not a production-grade classifier.

- English only.
- 20 predefined content categories.
- Approximately 1,868 deduplicated local examples after cleaning.
- Word and character TF-IDF features.
- Logistic Regression versus calibrated Linear SVM comparison.
- FastAPI inference API.
- Lightweight browser demo served by FastAPI.
- Top-k predictions with calibrated probabilities from the selected SVM.
- Uncertainty thresholding is not enabled.
- Not a moderation, safety, emotion, or personality classifier.
- Full dataset is not publicly distributed pending provenance review.

Live demo status: no hosted demo URL is published. Run the app locally.

Screenshot status: see `docs/SCREENSHOTS.md` for capture instructions.

## Categories

```text
Programming, Game, Music, Job hunting, Daily life, Design, Learning,
Food, Humor, Trivia, Math, Other, Poem, Anime, Science, Sports,
Movie, Hobby, Animal, Illust
```

## Architecture

```text
Browser demo
    -> FastAPI
        -> joblib sklearn pipeline
            -> FeatureUnion
                -> word TF-IDF n-grams
                -> character TF-IDF n-grams
            -> calibrated Linear SVM
```

Important files:

```text
api/main.py                  FastAPI app and browser route
web/                         Plain HTML/CSS/JS demo
src/dataset/prepare.py       Canonical CSV validation and deduplication
src/dataset/create_splits.py Deterministic persisted splits
src/training/train.py        Model comparison, test evaluation, artifact packaging
models/labels.json           Canonical label order
models/model_metadata.json   Verified model metadata
reports/                     Public-safe metrics and sanitized reports
docs/                        Release, model card, privacy, and policy docs
```

## Dataset

The canonical local source is `data/processed/posts_en.csv`, but the full file is not tracked for public release.

Required schema:

```text
text,label
```

Additional columns may exist locally, but training requires only `text` and `label`.

Verified local counts:

| Item | Count |
| --- | ---: |
| Original rows | 2,110 |
| Deduplicated rows | 1,868 |
| Exact duplicates removed | 242 |

Cleaning methodology:

- Reject missing `text` or `label` columns.
- Reject null or whitespace-only text.
- Reject null or whitespace-only labels.
- Normalize surrounding and repeated whitespace.
- Preserve wording otherwise.
- Fail if the same normalized text has conflicting labels.
- Remove exact duplicate normalized text-label rows before splitting.

## Persisted Splits

Splitting happens after deduplication with seed 42 and label stratification.

| Split | Rows | Ratio |
| --- | ---: | ---: |
| Train | 1,307 | 0.6997 |
| Validation | 280 | 0.1499 |
| Test | 281 | 0.1504 |

All 20 labels are represented in every split. Cross-split normalized-text overlap is 0.

## Model Comparison

Selection metric: validation macro F1.

| Candidate | Validation macro F1 | Validation weighted F1 | Validation accuracy |
| --- | ---: | ---: | ---: |
| Logistic Regression | 0.8182 | 0.8200 | 0.8214 |
| Calibrated Linear SVM | 0.8361 | 0.8362 | 0.8357 |

Selected model: calibrated Linear SVM.

## Final Held-Out Test Metrics

| Metric | Value |
| --- | ---: |
| Macro F1 | 0.8515 |
| Weighted F1 | 0.8506 |
| Accuracy | 0.8505 |

Lowest-performing categories by test F1:

| Category | F1 |
| --- | ---: |
| Learning | 0.7222 |
| Game | 0.7692 |
| Sports | 0.7742 |
| Science | 0.7826 |
| Daily life | 0.8000 |

Known frequent confusions:

- Game -> Sports: 3
- Anime -> Movie: 2
- Poem -> Animal: 2
- Science -> Learning: 2

## Local Setup

```text
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On WSL or Linux:

```text
source .venv/bin/activate
```

## Reproducible Workflow

These commands require the private local dataset to be present:

```text
python -m src.dataset.prepare --data data/processed/posts_en.csv
python -m src.dataset.create_splits --data data/processed/posts_en_clean.csv
python -m src.training.train --config configs/v1_english.yaml
```

Public-safe tests do not require the full dataset:

```text
python -m pytest
python scripts/verify_public_release.py
```

## Browser Demo

Start the app:

```text
python -m uvicorn api.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/
```

The browser demo includes example posts, a character counter, validation messages, top-three predictions, probability bars, category descriptions, model-version display, and an uncertainty notice.

## API Usage

Endpoints:

- `GET /`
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

Example local response from the current artifact:

```json
{
  "language": "en",
  "model_version": "english-baseline-v1",
  "predictions": [
    {"label": "Job hunting", "probability": 0.4661},
    {"label": "Game", "probability": 0.1004},
    {"label": "Hobby", "probability": 0.0801}
  ],
  "uncertainty_enabled": false
}
```

The highest probability is not guaranteed to be correct.

## Docker

Build:

```text
docker build -t sns-post-classifier .
```

Run:

```text
docker run --rm -p 8000:8000 sns-post-classifier
```

The Docker image does not copy the unresolved full dataset or local ignored model binary. Once a reviewed release asset exists, build with a fixed URL and hash:

```text
docker build \
  --build-arg SNS_MODEL_URL=<versioned-artifact-url> \
  --build-arg SNS_MODEL_SHA256=ea22db0362c41ce1156f225cd3dcaeae1f83b1e4270c6dce4bbeb4b517c558a8 \
  -t sns-post-classifier .
```

## Model Artifact Policy

`models/sns_classifier_v1.joblib` is not stored in Git.

Artifact details:

- Filename: `sns_classifier_v1.joblib`
- Model version: `english-baseline-v1`
- SHA256: `ea22db0362c41ce1156f225cd3dcaeae1f83b1e4270c6dce4bbeb4b517c558a8`
- Expected size: approximately 9.5 MB
- Planned distribution: GitHub Release asset after dataset and model distribution review

If the artifact is missing, `/health` reports `unavailable`, `/predict` returns a setup error, and the browser demo shows the setup issue.

## Privacy

The local application processes submitted text in memory and does not store it. The browser demo does not include analytics or telemetry. Uvicorn may log request paths and status codes, but the application does not log request bodies.

## Dataset Provenance

The full dataset provenance and redistribution rights are unresolved. The public repository includes schema, sample data, aggregate counts, hashes, and metrics, but not the full source dataset or derived split CSVs.

Full dataset public redistribution status:

```text
NOT APPROVED
```

## Known Limitations

- English only.
- 20 fixed categories.
- Short posts with overlapping topics can be misclassified.
- No uncertainty threshold is enabled.
- No multilingual support.
- No emotion or safety classification.
- No automatic retraining.
- Public users need a reviewed model artifact release or a local training dataset to run real inference.

## Roadmap

- Resolve dataset provenance and redistribution rights.
- Complete model artifact release review.
- Capture final screenshots.
- Verify Docker runtime with a release artifact.
- Add probability calibration analysis and uncertainty thresholding only if supported by validation evidence.
- Prepare `v1.0.0` release notes.

## License

Code is provided under the Apache License 2.0 in `LICENSE`.

The full dataset and model artifact have separate unresolved distribution status and are not covered for public redistribution by this README.
