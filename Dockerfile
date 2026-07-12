FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SNS_MODEL_PATH=/app/models/sns_classifier_v1.joblib \
    SNS_LABELS_PATH=/app/models/labels.json \
    SNS_METADATA_PATH=/app/models/model_metadata.json

WORKDIR /app

RUN addgroup --system app && adduser --system --ingroup app app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir -r requirements.txt

COPY api ./api
COPY src ./src
COPY web ./web
COPY models/labels.json models/model_metadata.json models/artifact_policy.json ./models/
COPY scripts/download_model.py ./scripts/download_model.py

ARG SNS_MODEL_URL=""
ARG SNS_MODEL_SHA256="ea22db0362c41ce1156f225cd3dcaeae1f83b1e4270c6dce4bbeb4b517c558a8"
RUN if [ -n "$SNS_MODEL_URL" ]; then \
      python scripts/download_model.py --url "$SNS_MODEL_URL" --sha256 "$SNS_MODEL_SHA256" --out models/sns_classifier_v1.joblib; \
    fi \
    && chown -R app:app /app

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import json, urllib.request; data=json.load(urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)); raise SystemExit(0 if data.get('status') == 'ok' else 1)"

CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
