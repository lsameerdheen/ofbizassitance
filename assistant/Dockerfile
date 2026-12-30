# Assistant module Dockerfile
# Build context: repository root
#   docker build -f assistant/Dockerfile -t ofbiz-assistant .

FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY assistant/requirements.txt ./requirements.txt
RUN pip install --prefix=/install -r requirements.txt


FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PYTHONPATH=/app \
    PORT=8087 \
    ASSISTANT_HOST=0.0.0.0 \
    ASSISTANT_PORT=8087

RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 10001 appuser

COPY --from=builder /install /usr/local

WORKDIR /app
# Copy only the assistant module (self-contained). Optional knowledge is mounted/copied if needed.
COPY --chown=appuser:appuser assistant/ /app/assistant/

# Optional: include local OFBiz knowledge/skills for context enrichment when present in build context
# (safe if directories exist; docker build will fail if missing, so keep them out by default)

RUN mkdir -p /app/assistant/outbox && chown -R appuser:appuser /app/assistant/outbox

USER appuser

EXPOSE 8087

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=5 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\",\"8087\")}/healthz', timeout=3).read()"

CMD ["sh", "-c", "uvicorn assistant.ofbizassistant:app --host ${ASSISTANT_HOST:-0.0.0.0} --port ${PORT:-8087}"]
