# Public Data Policy

The full Version 1 training dataset is not approved for public redistribution.

## Excluded From The Public Repository

The following files must not be tracked as public release content:

- `data/processed/posts_en.csv`
- `data/processed/posts_en_clean.csv`
- `data/processed/posts_en_clean_manifest.json`
- `data/splits/train.csv`
- `data/splits/validation.csv`
- `data/splits/test.csv`
- virtual environments and Python caches
- IDE state
- local audit reports containing workstation paths or post examples
- raw error-analysis examples containing source post text
- credentials, tokens, and local environment files

These files may exist in a local development checkout, but they are intentionally ignored or removed from the Git index for public release.

## Allowed Public Data

The repository may include:

- `data/README.md`
- `data/sample/posts_en_sample.csv`
- dataset schema and cleaning methodology
- aggregate row counts and class counts
- deterministic split hashes and aggregate split metadata
- validation and test metrics
- sanitized error-analysis summaries without verbatim source posts
- `models/labels.json`
- `models/model_metadata.json`

## Verification

Run:

```text
python scripts/verify_public_release.py
```

The script fails if prohibited full-dataset files, local paths, caches, model binaries, or unsanitized report examples are tracked or staged for public release.

## Current Dataset Status

The project uses approximately 1,868 deduplicated English examples for the local Version 1 model. The full dataset source, consent status, and redistribution license are unresolved.

Public dataset release status:

```text
NOT APPROVED
```

Do not publish the full dataset until provenance and redistribution rights are resolved.
