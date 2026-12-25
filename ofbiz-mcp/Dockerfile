# ofbiz-mcp Dockerfile (build context: repo root)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PYTHONPATH=/app \
    OKF_ROOT=/app/ofbiz-knowledge \
    OKF_DUCKDB=/tmp/ofbiz-okf.duckdb

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY ofbiz-mcp/src/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements.txt

COPY ofbiz-mcp/src /app/src
COPY ofbiz-knowledge /app/ofbiz-knowledge

EXPOSE 8000

CMD ["python", "-m", "src.ofbizmcp"]
