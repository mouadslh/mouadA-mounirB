# syntax=docker/dockerfile:1
FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements-api.txt .
RUN python -m pip install --no-cache-dir --prefix=/install -r requirements-api.txt

FROM python:3.12-slim AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 SENTIMENT_MODELE=/models/sentiment.joblib RAG_ACTIVER=0
WORKDIR /app
COPY --from=builder /install /usr/local
COPY api/ ./api/
COPY rag/ ./rag/
COPY sentiment_app/ ./sentiment_app/
RUN useradd --uid 10001 --create-home appuser && mkdir -p /models && chown 10001:10001 /models
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
