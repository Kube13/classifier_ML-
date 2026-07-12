# Release Checklist

Use this checklist before creating the first public GitHub release.

- [ ] All tests pass with `python -m pytest`.
- [ ] CI passes on `push` and `pull_request`.
- [ ] `python scripts/verify_public_release.py` passes.
- [ ] Private full dataset files are not tracked.
- [ ] Private full dataset files are not staged as added or modified.
- [ ] Dataset licensing decision is recorded.
- [ ] Model artifact policy is completed.
- [ ] Model artifact distribution review is completed.
- [ ] Model artifact SHA256 is verified.
- [ ] Screenshots are captured or screenshot placeholders are updated.
- [ ] Docker build is verified.
- [ ] Docker runtime API smoke test is verified with a model artifact.
- [ ] Local API smoke test covers `GET /`, `GET /health`, `GET /categories`, `GET /model-info`, `POST /predict`, and invalid input handling.
- [ ] Repository description and topics are prepared.
- [ ] Repository rename decision is recorded.
- [ ] Version tag is planned.
- [ ] Release notes are prepared.

Do not create the actual release until the dataset and model distribution questions are resolved.
