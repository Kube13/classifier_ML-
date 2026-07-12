# V1 Repository Audit

Audit date: 2026-07-11

Scope: inspect the existing repository for an honest, reproducible Version 1 English SNS post category classifier. No data files were deleted and no existing model artifacts were overwritten.

## Executive Summary

- The workspace path is `/mnt/d/sns_text_classifier`.
- The directory is not a usable Git worktree. It contains an empty `.git/` directory, so branch, remotes, status, and recent commits are unavailable.
- The active category list contains 20 canonical labels in `src/config.py`.
- The main English CSV dataset has 2,110 rows, 20 labels, no empty text/label rows, and 242 exact duplicate `(text, label)` groups.
- `data/processed/posts_en.json`, the current default training dataset, is stale relative to `posts_en.csv`: it has 2,060 rows and only 150 `Food` rows, while the CSV has 2,110 rows and 200 `Food` rows.
- Persisted split files under `data/splits/` are header-only CSVs or empty JSON arrays.
- Training currently does not deduplicate before splitting. It filters labels, then uses `GroupShuffleSplit` grouped by exact text.
- The default root model `models/sns_clf.joblib` is a Logistic Regression pipeline with native `predict_proba`, not an explicitly calibrated probability model. Some older/bundled SVM artifacts are `CalibratedClassifierCV` models.
- The packaged FastAPI service in `dist/sns_clf1_service/main.py` exposes `POST /predict` and `GET /health`.
- Tests are present but not runnable in this shell because `pytest` is missing from the Linux venv, the Windows-side venv fails from WSL, and the system Python lacks project dependencies.

## 1. Directory And File Structure

Current directory:

```text
/mnt/d/sns_text_classifier
```

Workspace file count:

| Scope | Count |
| --- | ---: |
| All files, including `.venv/` | 46,510 |
| Project files excluding `.venv/`, caches, and `__pycache__` | 125 |

Top-level structure:

```text
.
|-- .agents/
|-- .codex/
|-- .git/                         # empty, not a valid Git repository
|-- .gitignore
|-- .pytest_cache/
|-- .venv/                        # mixed Linux/Windows virtualenv content
|-- README.md
|-- __pycache__/
|-- data/
|   |-- keywords.json
|   |-- processed/
|   |-- raw/
|   `-- splits/
|-- dist/
|   |-- sns_clf1_service/
|   `-- sns_clf1_service.zip
|-- find_misclassified_sports.py
|-- kw_best_config.json
|-- kw_sweep_results_20260129_172009.json
|-- models/
|-- notebooks/
|-- requirements.txt
|-- reports/
|-- scripts/
|-- src/
|-- src_only.zip
`-- tests/
```

Project file inventory excluding `.venv/`, caches, and `__pycache__`:

```text
data/keywords.json
data/processed/posts.csv
data/processed/posts.json
data/processed/posts_en.csv
data/processed/posts_en.json
data/processed/posts_en_sorted.csv
data/processed/posts_en_sorted.json
data/processed/posts_ja.csv
data/processed/posts_ja.json
data/processed/posts_my.csv
data/processed/posts_my.json
data/raw/README.md
data/splits/test.csv
data/splits/test.json
data/splits/train.csv
data/splits/train.json
data/splits/valid.csv
data/splits/valid.json
dist/sns_clf1_service/Dockerfile
dist/sns_clf1_service/main.py
dist/sns_clf1_service/models/sns_clf1.joblib
dist/sns_clf1_service/models/sns_clf5.joblib
dist/sns_clf1_service/README.md
dist/sns_clf1_service/requirements.txt
dist/sns_clf1_service.zip
find_misclassified_sports.py
kw_best_config.json
kw_sweep_results_20260129_172009.json
models/
notebooks/exploration.ipynb
README.md
requirements.txt
scripts/
src/
src_only.zip
tests/test_predict.py
```

## 2. Dataset Files And Schemas

All dataset/lexicon files under `data/`:

| File | Bytes | Schema or root | Rows | Notes |
| --- | ---: | --- | ---: | --- |
| `data/processed/posts.csv` | 15 | `id,text,label` | 0 | Header only |
| `data/processed/posts_en.csv` | 144,852 | `text,label,source` | 2,110 | Main English CSV |
| `data/processed/posts_en_sorted.csv` | 144,912 | `text,label,source` | 2,110 | Sorted copy |
| `data/processed/posts_ja.csv` | 0 | none | 0 | Empty file |
| `data/processed/posts_my.csv` | 22 | `text,label,source,lang` | 0 | Header only |
| `data/processed/posts.json` | 2 | JSON list | 0 | Empty array |
| `data/processed/posts_en.json` | 288,133 | `label,source,text` | 2,060 | Default training dataset, stale versus CSV |
| `data/processed/posts_en_sorted.json` | 294,667 | `label,source,text` | 2,110 | Sorted JSON copy |
| `data/processed/posts_ja.json` | 2 | JSON list | 0 | Empty array |
| `data/processed/posts_my.json` | 2 | JSON list | 0 | Empty array |
| `data/splits/train.csv` | 15 | `id,text,label` | 0 | Header only |
| `data/splits/valid.csv` | 15 | `id,text,label` | 0 | Header only |
| `data/splits/test.csv` | 15 | `id,text,label` | 0 | Header only |
| `data/splits/train.json` | 2 | JSON list | 0 | Empty array |
| `data/splits/valid.json` | 2 | JSON list | 0 | Empty array |
| `data/splits/test.json` | 2 | JSON list | 0 | Empty array |
| `data/keywords.json` | 1,842 | JSON object with `Anime`, `Game`, `Movie`, `Music`, `Sports` | 0 row dataset | Keyword lexicon, not labeled posts |

## 3. Total Rows In Each Dataset

The row counts are the same as the table above. Important active counts:

- `data/processed/posts_en.csv`: 2,110 rows.
- `data/processed/posts_en_sorted.csv`: 2,110 rows.
- `data/processed/posts_en.json`: 2,060 rows.
- `data/processed/posts_en_sorted.json`: 2,110 rows.
- All files in `data/splits/`: 0 rows.

## 4. Label Names And Rows Per Label

Canonical labels from `src/config.py`:

```text
Programming, Game, Music, Job hunting, Daily life, Design, Learning,
Food, Humor, Trivia, Math, Other, Poem, Anime, Science, Sports,
Movie, Hobby, Animal, Illust
```

Label counts:

| Label | `posts_en.csv` / sorted CSV / sorted JSON | `posts_en.json` |
| --- | ---: | ---: |
| Animal | 100 | 100 |
| Anime | 100 | 100 |
| Daily life | 100 | 100 |
| Design | 100 | 100 |
| Food | 200 | 150 |
| Game | 100 | 100 |
| Hobby | 100 | 100 |
| Humor | 100 | 100 |
| Illust | 100 | 100 |
| Job hunting | 100 | 100 |
| Learning | 100 | 100 |
| Math | 100 | 100 |
| Movie | 100 | 100 |
| Music | 100 | 100 |
| Other | 100 | 100 |
| Poem | 100 | 100 |
| Programming | 100 | 100 |
| Science | 100 | 100 |
| Sports | 110 | 110 |
| Trivia | 100 | 100 |
| Total | 2,110 | 2,060 |

## 5. Empty Or Invalid Rows

- `data/processed/posts_en.csv`: 0 empty or invalid rows.
- `data/processed/posts_en_sorted.csv`: 0 empty or invalid rows.
- `data/processed/posts_en.json`: 0 empty or invalid rows.
- `data/processed/posts_en_sorted.json`: 0 empty or invalid rows.
- `data/processed/posts_ja.csv`: invalid as a dataset file because it is 0 bytes and has no header.
- Header-only CSVs and empty JSON arrays have 0 data rows, so no row-level invalid records were present.

The existing checker confirmed for `posts_en.csv`:

```text
No empty text rows
All labels match your category list
Duplicate rows (same text+label): 242
Total rows: 2110
Unique labels used: 20 / 20
```

## 6. Exact Duplicate Text-Label Pairs

Duplicate definition used here: exact raw `(text, label)` pair match after excluding rows with empty text/label.

| Dataset | Rows | Unique texts | Unique text-label pairs | Duplicate pair groups | Extra duplicate rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| `data/processed/posts_en.csv` | 2,110 | 1,868 | 1,868 | 242 | 242 |
| `data/processed/posts_en_sorted.csv` | 2,110 | 1,868 | 1,868 | 242 | 242 |
| `data/processed/posts_en.json` | 2,060 | 1,868 | 1,868 | 192 | 192 |
| `data/processed/posts_en_sorted.json` | 2,110 | 1,868 | 1,868 | 242 | 242 |

All duplicate groups observed have count 2. Duplicate groups by label in `posts_en.csv`:

| Label | Duplicate groups |
| --- | ---: |
| Animal | 18 |
| Anime | 16 |
| Design | 2 |
| Food | 54 |
| Hobby | 18 |
| Humor | 8 |
| Illust | 18 |
| Learning | 1 |
| Math | 9 |
| Movie | 20 |
| Other | 14 |
| Poem | 16 |
| Science | 20 |
| Sports | 19 |
| Trivia | 9 |

Labels with 0 duplicate groups in `posts_en.csv`: `Daily life`, `Game`, `Job hunting`, `Music`, `Programming`.

`posts_en.json` has the same duplicate pattern except `Food` has only 4 duplicate groups because that JSON file is missing 50 Food rows present in the CSV.

Example exact duplicate groups:

```text
Animal | Animal facts are surprisingly interesting. | count 2
Animal | Cats act like they pay rent. | count 2
Anime | Anime fight scenes are pure art. | count 2
Food | Made ramen for dinner. | count 2
Sports | Following Serena Williams highlights from the Wimbledon tournament | count 2
```

## 7. Duplicate Text Assigned To Conflicting Labels

No duplicate text assigned to conflicting labels was found in any text-label dataset.

## 8. Existing Training And Preprocessing Scripts

| File | Purpose | Audit note |
| --- | --- | --- |
| `src/training/train.py` | Builds TF-IDF word + char features, optional keyword features, calibrated Linear SVM, tuned Logistic Regression, metrics, and joblib bundle | Mutating if executed normally: writes model and metrics. CLI help says CSV, but implementation reads JSON. |
| `src/dataset/check_dataset.py` | Checks CSV columns, empty text, unknown labels, label counts, exact duplicate rows | Read-only. Passed on `posts_en.csv` in `.venv/bin/python`. |
| `src/dataset/add_language.py` | Adds `lang` column by regex script detection | Mutating: writes output CSV. |
| `src/dataset/split_by_language.py` | Splits a `text,label,lang` CSV into per-language CSVs | Mutating: writes `posts_<lang>.csv`. |
| `src/dataset/make_dataset.py` | Excel-to-CSV and processed CSV loader helpers | Utility module. |
| `scripts/append_food.py` | Appends 50 synthetic Food rows to `posts_en.csv` | Mutating: not run. |
| `scripts/csv_to_json.py` | Converts `posts_en.csv` to `posts_en.json` | Mutating: overwrites JSON, not run. |
| `scripts/convert_all_csv.py` | Converts several CSV files to JSON | Mutating: overwrites JSON, not run. |
| `scripts/count_labels.py` | Counts labels in `posts_en.csv` | Mutating: writes `models/posts_en_label_counts.json`, not run. |
| `scripts/kw_sweep.py` | Runs repeated training jobs for keyword weights | Mutating: writes models, metrics, sweep JSON, not run. |
| `scripts/compare_kw_baseline.py` | Compares confusion matrix diagonal counts for selected labels | Read-only. Passed. |
| `scripts/batch_predict.py` | Writes batch prediction CSV | Mutating by default, not run. |
| `scripts/zip_src_only.py` | Rebuilds `src_only.zip` | Mutating: overwrites zip, not run. |
| `scripts/scaffold.py` | Scaffolds/overwrites project files | Mutating: not run. |
| `find_misclassified_sports.py` | Recreates training split and prints misclassified Sports rows | Broken: points to missing `models/sns_clf15.joblib`. |
| `scripts/audit_repository.py` | Read-only audit script added during this checkpoint | Reads datasets, metrics, model bundles, and API decorators. |

Training details from `src/training/train.py`:

- Word TF-IDF: `analyzer="word"`, `ngram_range=(1, 2)`, `max_features=250000`.
- Character TF-IDF: `analyzer="char_wb"`, `ngram_range=(3, 5)`, `max_features=300000`.
- Optional keyword features from `data/keywords.json`.
- Linear SVM path: `LinearSVC` wrapped in `CalibratedClassifierCV(method="sigmoid", cv=3)`.
- Logistic Regression path: native `LogisticRegression(..., solver="lbfgs")`, tuned over `C=[1.0,2.0,4.0,8.0]` and `class_weight=[None,"balanced"]`.
- Saved main model is the tuned Logistic Regression pipeline.

## 9. Existing Model Artifacts

Model-like artifacts:

| Location | Count |
| --- | ---: |
| `models/**/*.joblib` | 53 |
| `dist/**/*.joblib` | 2 |
| `models/**/*.joblib.bak` | 1 |
| Total joblib/joblib.bak files | 56 |

Root model artifacts:

| File | Bytes | Classifier | Probability source |
| --- | ---: | --- | --- |
| `models/sns_clf.joblib` | 3,274,280 | LogisticRegression | Native `predict_proba`, not explicit calibration |
| `models/sns_clf1.joblib` | 4,032,725 | LogisticRegression | Native `predict_proba`, not explicit calibration |
| `models/sns_clf.joblib.bak` | 2,775,039 | Not fully audited by script because suffix is `.bak` | Backup artifact |

Model inventory summary:

- Many older artifacts under `models/20260129_1751_size_*`.
- Size-bucket artifacts include both `CalibratedClassifierCV` SVM pipelines and `LogisticRegression` pipelines.
- `dist/sns_clf1_service/models/sns_clf1.joblib` and `dist/sns_clf1_service/models/sns_clf5.joblib` load as `CalibratedClassifierCV` pipelines in the pinned venv.
- Loading root Logistic Regression artifacts in `.venv/bin/python` shows scikit-learn version warnings for artifacts created with scikit-learn 1.6.1 while the venv pins 1.4.2.

## 10. Existing API Code And Endpoints

Source inference helper:

- `src/inference/predict.py`
- Default model path comes from `src/config.py`: `models/sns_clf.joblib`.
- `predict_text(text, topk=5)` returns sorted `{"label", "score"}` results from `predict_proba` when available, otherwise a single prediction with score `1.0`.
- `health()` checks model load and labels.

FastAPI service:

- File: `dist/sns_clf1_service/main.py`
- Default service model path: `models/sns_clf1.joblib`, relative to the service working directory.
- Endpoints:

| Method | Path | Function |
| --- | --- | --- |
| POST | `/predict` | `predict(req: PredictRequest)` |
| GET | `/health` | `health()` |

Packaged service verification from `dist/sns_clf1_service/` with `.venv/bin/python`:

```text
{'status': 'ok', 'model_path': 'models/sns_clf1.joblib', 'labels_loaded': True}
[{'label': 'Food', 'score': 0.12012341226599606}, {'label': 'Anime', 'score': 0.09081899738659172}, {'label': 'Job hunting', 'score': 0.06704741073158332}]
```

## 11. Existing Evaluation Reports And Metrics

Metric files:

| File | Kind | Accuracy | Macro F1 | Weighted F1 | Confusion total |
| --- | --- | ---: | ---: | ---: | ---: |
| `models/metrics/classification_report.json` | classification report | 0.7769607843 | 0.7714983745 | 0.7801796386 | |
| `models/metrics/classification_report_log_reg_tuned.json` | classification report | 0.7818627451 | 0.7701091252 | 0.7821806670 | |
| `models/metrics/confusion_matrix.json` | confusion matrix | | | | 408 |
| `models/metrics/confusion_matrix_log_reg_tuned.json` | confusion matrix | | | | 408 |
| `models/metrics/kw_run/classification_report.json` | classification report | 0.5686274510 | 0.5637995426 | 0.5883554831 | |
| `models/metrics/kw_run/classification_report_log_reg_tuned.json` | classification report | 0.6078431373 | 0.5908681543 | 0.6172419267 | |
| `models/metrics/kw_run/confusion_matrix.json` | confusion matrix | | | | 204 |
| `models/metrics/kw_run/confusion_matrix_log_reg_tuned.json` | confusion matrix | | | | 204 |

Other evaluation/config files:

- `kw_sweep_results_20260129_172009.json`: keyword sweep results.
- `models/kw_best_config.json`: selected run `music=0.2,sports=0.4`, macro F1 `0.5826729308675278`, `music_f1=0.6666666666666666`, `sports_f1=0.36363636363636365`.
- `kw_best_config.json`: current training keyword config: `kw_mode=count`, `kw_weight=0.2`, weights `Anime=1.0`, `Game=1.0`, `Sports=0.4`, `Music=0.2`.
- `models/predictions_kw_best_verify.csv`: saved manual batch predictions.
- `models/posts_en_label_counts.json`: label counts for the 2,110-row CSV.
- `models/README_sizes.md`: model size bucket index.

`scripts/compare_kw_baseline.py` output:

```text
Anime: 6 -> 20 | +14
Sports: 12 -> 12 | +0
Game: 4 -> 13 | +9
Movie: 7 -> 11 | +4
Music: 10 -> 14 | +4
```

## 12. Dataset Splitting Versus Deduplication

Current training split behavior:

- `src/training/train.py` reads JSON, drops null text/label rows, normalizes labels, filters to canonical categories, then creates `groups = df["text"]`.
- It runs `GroupShuffleSplit(n_splits=1, test_size=args.test_size, random_state=42)` using exact text as the group.
- No `drop_duplicates` call exists in the active training path.

Conclusion: splitting currently happens without deduplication. Exact duplicate text rows are grouped to reduce train/test leakage, but duplicate rows remain in the dataset and can affect class balance and effective sample weight.

Persisted split files in `data/splits/` are empty, so no meaningful persisted split can be audited.

## 13. Probability Or Decision Score Status

The current root inference default is `models/sns_clf.joblib`.

- `models/sns_clf.joblib`: Logistic Regression pipeline, has native `predict_proba`.
- This is not only a decision score fallback.
- It is also not an explicitly calibrated model, because the active saved main model is Logistic Regression rather than `CalibratedClassifierCV`.
- The SVM training path and several older/bundled artifacts use `CalibratedClassifierCV`, which does produce calibrated probabilities by sigmoid calibration.
- The API/inference code names the returned value `score`; it does not distinguish calibrated probabilities from native Logistic Regression probabilities.

Recommendation for public V1 wording: call root-model outputs "model probability estimates" unless the final V1 artifact is explicitly calibrated and evaluated for calibration.

## 14. Test Status And Broken Commands

Environment observations:

| Environment | Status |
| --- | --- |
| System `python3` | Python 3.12.3, scikit-learn 1.8.0, joblib 1.5.3, missing pandas and pytest |
| `.venv/bin/python` | Python 3.12.3, pandas 2.2.1, scikit-learn 1.4.2, joblib 1.3.2, missing pytest |
| `.venv/Scripts/python.exe` | Windows-side executable present, not usable from this WSL shell |

Commands that passed:

```text
python3 scripts/audit_repository.py
.venv/bin/python scripts/audit_repository.py
.venv/bin/python -m src.dataset.check_dataset --data data/processed/posts_en.csv
python3 -m src.inference.predict --text "Made ramen for dinner" --topk 3
python3 scripts/compare_kw_baseline.py
.venv/bin/python -m src.training.train --help
/mnt/d/sns_text_classifier/.venv/bin/python - <<'PY' ... import packaged FastAPI service ...
```

Commands that failed:

```text
python3 -m pytest -q
```

Failure: `No module named pytest`.

```text
.venv/bin/python -m pytest -q
```

Failure: `No module named pytest`.

```text
.venv/Scripts/python.exe -m pytest -q
```

Failure from WSL: `UtilBindVsockAnyPort:307: socket failed 1`.

```text
python3 -m src.dataset.check_dataset --data data/processed/posts_en.csv
```

Failure: `ModuleNotFoundError: No module named 'pandas'`.

```text
.venv/bin/python -m src.inference.predict --text "Made ramen for dinner" --topk 3
```

Failure under pinned scikit-learn 1.4.2: `sklearn.exceptions.NotFittedError: idf vector is not fitted` after version warnings for a model created with scikit-learn 1.6.1.

```text
.venv/bin/python find_misclassified_sports.py
```

Failure: `FileNotFoundError: models/sns_clf15.joblib`.

Safe commands intentionally not run because they mutate data, models, metrics, or archives:

```text
python -m src.training.train
python scripts/append_food.py
python scripts/csv_to_json.py
python scripts/convert_all_csv.py
python scripts/count_labels.py
python scripts/kw_sweep.py
python scripts/batch_predict.py
python scripts/scaffold.py
python scripts/zip_src_only.py
```

## 15. Git Status, Branch, Remotes, Recent Commits

Git commands from `/mnt/d/sns_text_classifier` fail:

```text
fatal: not a git repository (or any parent up to mount point /mnt)
Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set).
```

Observed filesystem state:

- `.git/` exists but is empty.
- Current branch: unavailable.
- Remotes: unavailable.
- Recent commits: unavailable.
- `git status --short --branch`: unavailable.

This is a blocker for public GitHub publication until a valid Git repository is initialized or restored.

## Files Created Or Modified By This Checkpoint

Created:

- `scripts/audit_repository.py`
- `reports/V1_REPOSITORY_AUDIT.md`

No data files were changed. No model artifacts were deleted or overwritten.

## Commands Executed

Repository and file inventory:

```text
pwd
rg --files -uu
ls -la
find . -maxdepth 4 ... -print
find . -maxdepth 4 -type f ... -printf '%p\t%s bytes\n'
find . -maxdepth 2 -name .git ...
find . -type f | wc -l
find . -path './.venv' -prune ... -type f -print | wc -l
find . -maxdepth 2 -type d ... | sort
wc -l data/processed/posts_en.csv data/processed/posts_en_sorted.csv data/processed/posts.csv data/splits/train.csv data/splits/valid.csv data/splits/test.csv
```

Git:

```text
git status --short --branch
git branch --show-current
git remote -v
git log --oneline -5
```

Source inspection:

```text
sed -n ... README.md requirements.txt src/config.py src/training/train.py src/inference/predict.py tests/test_predict.py
sed -n ... src/dataset/*.py src/features/*.py scripts/*.py dist/sns_clf1_service/*.py
nl -ba ... source files for line references
```

Audit and verification:

```text
python3 scripts/audit_repository.py
.venv/bin/python scripts/audit_repository.py
.venv/bin/python -m src.dataset.check_dataset --data data/processed/posts_en.csv
python3 -m src.inference.predict --text "Made ramen for dinner" --topk 3
.venv/bin/python -m src.inference.predict --text "Made ramen for dinner" --topk 3
python3 scripts/compare_kw_baseline.py
.venv/bin/python -m src.training.train --help
.venv/bin/python find_misclassified_sports.py
/mnt/d/sns_text_classifier/.venv/bin/python - <<'PY' ... packaged service import ...
```

Environment checks:

```text
python3 --version
.venv/bin/python --version
python3 -m pip show scikit-learn pandas joblib pytest
.venv/bin/python -m pip show scikit-learn pandas joblib pytest
find .venv -maxdepth 3 \( -name 'pytest*' -o -name 'py.test*' \) -print
ls -la .venv/bin
ls -la .venv/Scripts | head -40
```

## Verified Findings

- The intended 20 canonical labels are present in code.
- The active English CSV has all 20 labels, but class balance is not uniform: `Food=200`, `Sports=110`, all others `100`.
- The training default points to `posts_en.json`, not `posts_en.csv`, and that JSON file is stale.
- Exact duplicates are substantial in the English dataset and should be handled before claiming reproducible evaluation.
- No conflicting duplicate text labels were found.
- Persisted train/valid/test splits are empty.
- Training evaluates on an in-memory `GroupShuffleSplit`, not on versioned split files.
- Root inference and packaged service use different default model paths and can produce different scores.
- The root default model fails under the pinned venv with `NotFittedError`, but runs under system scikit-learn 1.8.0 with warnings.
- The packaged service model loads and predicts under the pinned venv when run from `dist/sns_clf1_service/`.
- Tests cannot currently be run in this shell.
- Git metadata is missing.

## Blockers

1. Restore or initialize a valid Git repository before public GitHub publication.
2. Fix the Python environment so one documented command can install and run tests.
3. Choose one canonical English dataset file and sync CSV/JSON representations.
4. Deduplicate before splitting or explicitly document why duplicates are retained.
5. Generate and persist deterministic train/valid/test split files.
6. Rebuild one final V1 model artifact in the pinned environment and verify it loads with the same dependency versions.
7. Align source inference and packaged API to the same final model artifact.
8. Decide whether public confidence scores are native probability estimates or calibrated probabilities, then document accordingly.

## Recommended Next Implementation Checkpoint

Checkpoint: V1 reproducibility cleanup, without redesigning the app.

Recommended tasks:

1. Repair Git metadata and commit the current audit state.
2. Add `pytest` to dev/test dependencies or document a separate dev requirements file.
3. Select `data/processed/posts_en.csv` or `posts_en.json` as canonical, regenerate the other from it, and remove stale ambiguity.
4. Add a deterministic dataset preparation script that validates labels, removes or reports duplicates, then writes versioned train/valid/test splits.
5. Update training CLI help and implementation so the documented input format matches the actual parser.
6. Retrain exactly one V1 Logistic Regression and one V1 Linear SVM comparison using the frozen split.
7. Save one final public model bundle plus metrics, confusion matrix, and a short model card.
8. Add tests for dataset validation, model loading, top-3 inference shape, and FastAPI `/health` and `/predict`.
