# Model Comparison

Selection uses validation macro F1 as the primary metric. Ties are resolved using validation weighted F1, then validation accuracy, then the simpler Logistic Regression candidate.

Training uses `data/splits/train.csv` only. Selection uses `data/splits/validation.csv` only. Test metrics were not computed until after selection.

## Candidate Configurations

### logistic_regression

```json
{
  "classifier": {
    "C": 1.0,
    "class_weight": "balanced",
    "max_iter": 1000,
    "random_state": 42,
    "solver": "lbfgs",
    "type": "LogisticRegression"
  },
  "feature_architecture": "FeatureUnion(word-level TF-IDF n-grams, character-level TF-IDF n-grams)",
  "features": {
    "char": {
      "analyzer": "char_wb",
      "lowercase": true,
      "max_features": 300000,
      "min_df": 1,
      "ngram_range": [
        3,
        5
      ]
    },
    "word": {
      "analyzer": "word",
      "lowercase": true,
      "max_features": 250000,
      "min_df": 1,
      "ngram_range": [
        1,
        2
      ]
    }
  }
}
```

### calibrated_linear_svm

```json
{
  "classifier": {
    "base_estimator": {
      "C": 1.0,
      "class_weight": "balanced",
      "dual": "auto",
      "random_state": 42,
      "type": "LinearSVC"
    },
    "calibration_cv": 3,
    "calibration_fit_data": "training split only",
    "calibration_method": "sigmoid",
    "type": "CalibratedClassifierCV"
  },
  "feature_architecture": "FeatureUnion(word-level TF-IDF n-grams, character-level TF-IDF n-grams)",
  "features": {
    "char": {
      "analyzer": "char_wb",
      "lowercase": true,
      "max_features": 300000,
      "min_df": 1,
      "ngram_range": [
        3,
        5
      ]
    },
    "word": {
      "analyzer": "word",
      "lowercase": true,
      "max_features": 250000,
      "min_df": 1,
      "ngram_range": [
        1,
        2
      ]
    }
  }
}
```

## Validation Metrics

| Candidate | Validation macro F1 | Validation weighted F1 | Validation accuracy |
| --- | ---: | ---: | ---: |
| logistic_regression | 0.8182 | 0.8200 | 0.8214 |
| calibrated_linear_svm | 0.8361 | 0.8362 | 0.8357 |

Per-class validation precision, recall, and F1 for all 20 labels are recorded in `reports/model_comparison.json`.

Selected model: `calibrated_linear_svm`

`calibrated_linear_svm` was selected because it had the highest validation macro F1 (0.8361) compared with `logistic_regression` (0.8182). No tie-breaker changed the selection. If macro F1 ties in a future run, validation weighted F1, validation accuracy, and then simpler Logistic Regression preference resolve the tie.
