# OFBiz Assistant Dockerfile
# Build context: repository root
#   docker build -f assistant/Dockerfile -t ofbiz-assistant .

# ---------- builder ----------
FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY assistant/requirements.txt ./requirements.txt
RUN pip install --prefix=/install -r requirements.txt

# ---------- runtime ----------
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PYTHONPATH=/app \
    PORT=8087 \
    ASSISTANT_HOST=0.0.0.0 \
    ASSISTANT_PORT=8087 \
    HANDOFF_OUTBOX=/app/assistant/outbox

RUN useradd -m -u 10001 appuser

COPY --from=builder /install /usr/local

WORKDIR /app

# Copy only the self-contained assistant runtime modules (exclude tests, scratch files, outbox)
COPY --chown=appuser:appuser \
    assistant/__init__.py \
    assistant/config.py \
    assistant/enterprise.py \
    assistant/enterprise_ops.py \
    assistant/ofbiz_client.py \
    assistant/ofbizassistant.py \
    assistant/systemoneclient.py \
    assistant/systemonedecision.py \
    /app/assistant/

# Local OFBiz knowledge used by _load_local_knowledge to enrich System One decisions.
# Optional at runtime (module degrades gracefully if absent), included here for richer routing.
COPY --chown=appuser:appuser ofbiz-knowledge/ /app/ofbiz-knowledge/

RUN mkdir -p /app/assistant/outbox && chown -R appuser:appuser /app/assistant

USER appuser

EXPOSE 8087

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=5 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('ASSISTANT_PORT', os.environ.get('PORT', '8087')) + '/healthz', timeout=3).read()"

CMD ["sh", "-c", "exec uvicorn assistant.ofbizassistant:app --host ${ASSISTANT_HOST:-0.0.0.0} --port ${ASSISTANT_PORT:-${PORT:-8087}}"]
