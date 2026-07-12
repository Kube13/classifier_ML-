# Model Card

## Model Name

SNS Post Classifier - English Baseline

## Version

`english-baseline-v1`

## Intended Use

Classify one short English social-media-style post into one of 20 predefined content categories for demos, portfolio review, and reproducible baseline experimentation.

## Out-Of-Scope Use

This model is not a moderation, safety, emotion, personality, mental-health, legal, hiring, or high-stakes classifier. It does not support Burmese, Japanese, multilingual input, automatic retraining, or open-ended taxonomy discovery.

## Categories

Programming, Game, Music, Job hunting, Daily life, Design, Learning, Food, Humor, Trivia, Math, Other, Poem, Anime, Science, Sports, Movie, Hobby, Animal, Illust.

## Model Architecture

The selected model is a calibrated Linear SVM:

- word-level TF-IDF n-grams, range 1 to 2
- character-level TF-IDF n-grams, range 3 to 5, `char_wb`
- `FeatureUnion` for combined features
- `LinearSVC`
- `CalibratedClassifierCV` with sigmoid calibration and 3-fold cross-validation on the training split

The comparison candidate was Logistic Regression with the same feature architecture.

## Training-Data Summary

The local canonical source dataset has 2,110 English rows across 20 labels. Exact duplicate normalized text-label rows are removed before splitting, leaving 1,868 deduplicated examples.

The full dataset is not included in the public repository because provenance and redistribution rights are unresolved.

## Preprocessing

Dataset preparation:

- requires `text` and `label`
- rejects null or empty text
- rejects null or empty labels
- normalizes leading, trailing, and repeated whitespace
- preserves original wording otherwise
- fails on conflicting labels for the same normalized text
- removes exact duplicate normalized text-label rows

## Split Methodology

Splitting occurs after deduplication with seed 42 and stratification by label.

| Split | Rows | Ratio |
| --- | ---: | ---: |
| Train | 1,307 | 0.6997 |
| Validation | 280 | 0.1499 |
| Test | 281 | 0.1504 |

All 20 labels appear in every split. Cross-split normalized-text overlap is 0.

## Validation Metrics

| Candidate | Macro F1 | Weighted F1 | Accuracy |
| --- | ---: | ---: | ---: |
| Logistic Regression | 0.8182 | 0.8200 | 0.8214 |
| Calibrated Linear SVM | 0.8361 | 0.8362 | 0.8357 |

The calibrated Linear SVM was selected by validation macro F1.

## Test Metrics

Final held-out test metrics for the selected calibrated Linear SVM:

| Metric | Value |
| --- | ---: |
| Macro F1 | 0.8515 |
| Weighted F1 | 0.8506 |
| Accuracy | 0.8505 |

## Per-Category Weaknesses

Lowest test F1 categories:

| Category | F1 | Precision | Recall |
| --- | ---: | ---: | ---: |
| Learning | 0.7222 | 0.6190 | 0.8667 |
| Game | 0.7692 | 0.9091 | 0.6667 |
| Sports | 0.7742 | 0.7059 | 0.8571 |
| Science | 0.7826 | 0.8182 | 0.7500 |
| Daily life | 0.8000 | 0.8000 | 0.8000 |

## Known Confusions

Most frequent test confusions:

- Game -> Sports: 3
- Anime -> Movie: 2
- Poem -> Animal: 2
- Science -> Learning: 2

Known overlapping category boundaries include Anime versus Illust, Programming versus Learning, Hobby versus Game, Daily life versus Other, Movie versus Anime, and Job hunting versus Programming or Learning.

## Calibration Method

The selected SVM uses `CalibratedClassifierCV` with sigmoid calibration and 3-fold cross-validation on the training split. Reported probabilities are from the fitted calibration layer, not raw SVM decision scores.

## Uncertainty Status

Uncertainty thresholding is disabled. No defensible validation-calibrated uncertainty threshold has been established.

## Privacy Considerations

The local FastAPI application processes submitted text in memory and does not store requests. The browser demo does not use analytics or telemetry.

The full training dataset is not publicly distributed. Sanitized public reports do not include verbatim source post examples.

## Ethical Limitations

Short-text classification can be brittle. Predictions may be wrong, especially for ambiguous or multi-topic posts. Do not use this model for moderation, safety enforcement, profiling, or consequential decisions.

## Dataset Provenance Status

Dataset provenance and redistribution rights are unresolved. The full dataset is not approved for public release.

## Artifact Hash

`models/sns_classifier_v1.joblib`

SHA256:

```text
ea22db0362c41ce1156f225cd3dcaeae1f83b1e4270c6dce4bbeb4b517c558a8
```

The artifact is not stored in Git. It is planned as a reviewed GitHub Release asset.
