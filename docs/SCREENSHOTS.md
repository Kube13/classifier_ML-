# Screenshot Instructions

No public screenshot has been captured in this checkpoint.

To capture one locally:

1. Ensure `models/sns_classifier_v1.joblib` exists locally.
2. Start the app:

   ```text
   python -m uvicorn api.main:app --reload
   ```

3. Open `http://127.0.0.1:8000/`.
4. Enter a safe synthetic post, for example:

   ```text
   I finished building my React portfolio
   ```

5. Capture both:

   - desktop viewport around 1440px wide
   - mobile viewport around 390px wide

6. Save screenshots under `docs/screenshots/` before release if you decide to include them.

Do not use examples copied from the unresolved full dataset in screenshots.
