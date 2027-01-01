# DeployGuard 2.0 — CivicTrack runtime image (Member 2: containerization)
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py config.py models.py ./
COPY civictrack/ civictrack/
COPY resilience/ resilience/
COPY templates/ templates/
COPY static/ static/

RUN mkdir -p /data \
    && useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app /data

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -fsS http://127.0.0.1:5000/health || exit 1

# Single worker: consistent /health during failure-demo (multi-worker can flap 200/503)
CMD ["gunicorn", "--preload", "--bind", "0.0.0.0:5000", "--workers", "1", "app:app"]