# Model Artifact Policy

Selected policy: publish `models/sns_classifier_v1.joblib` later as a versioned GitHub Release asset, not as a tracked Git file.

The model artifact is currently generated locally and ignored by Git. This avoids committing a binary model derived from a dataset whose public redistribution rights are not yet verified, while still allowing a reviewed release asset workflow later.

## Artifact Details

| Field | Value |
| --- | --- |
| Filename | `sns_classifier_v1.joblib` |
| Expected local path | `models/sns_classifier_v1.joblib` |
| Model version | `english-baseline-v1` |
| Expected size | approximately 9.5 MB |
| SHA256 | `ea22db0362c41ce1156f225cd3dcaeae1f83b1e4270c6dce4bbeb4b517c558a8` |
| Distribution plan | GitHub Release asset after license/provenance review |
| Stored in Git | No |
| Requires dataset-license review | Yes |

## Missing Artifact Behavior

The FastAPI application starts without downloading any model automatically. If the model artifact is missing, `/health` reports `unavailable`, prediction endpoints return a setup error, and the browser demo shows a setup message.

## Downloader

Use the downloader only with a fixed versioned URL and expected SHA256:

```text
python scripts/download_model.py --url <versioned-artifact-url> --sha256 ea22db0362c41ce1156f225cd3dcaeae1f83b1e4270c6dce4bbeb4b517c558a8
```

The downloader:

- requires an explicit URL or policy file with a non-placeholder URL
- verifies SHA256 before moving the file into place
- refuses mismatched artifacts
- writes through a temporary file
- never imports or executes downloaded content
- is not run automatically during tests

## Release Asset Placeholder

The planned release asset URL is intentionally a placeholder until a GitHub release is created:

```text
https://github.com/Kube13/sns-post-classifier/releases/download/v1.0.0/sns_classifier_v1.joblib
```

Do not publish or upload the artifact until the model distribution review is complete.
