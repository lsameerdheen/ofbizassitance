--Creates the database, pgvector extension, and the two schemas LangGraph stores use (store for long-term memory; checkpoints is created by AsyncPostgresSaver 
--if you ever swap Redis, but we pre-create it anyway so migrations are idempotent).
-- Runs once when the Postgres data volume is first created.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Long-term memory namespace (AsyncPostgresStore)
CREATE SCHEMA IF NOT EXISTS store;

-- Short-term checkpoint namespace (used if you ever run Postgres-only mode)
CREATE SCHEMA IF NOT EXISTS checkpoints;

---Waits for Redis and Postgres, runs the one-time setup() migrations, then launches the app.
entrypoint.sh
---------------------
#!/usr/bin/env bash
set -euo pipefail

echo "[entrypoint] waiting for Redis ${REDIS_URL}…"
python - <<'PY'
import asyncio, os, sys
import redis.asyncio as redis

async def wait():
    url = os.environ["REDIS_URL"]
    for _ in range(60):
        try:
            r = redis.from_url(url)
            await r.ping()
            await r.aclose()
            return
        except Exception:
            await asyncio.sleep(1)
    sys.exit("Redis never became ready")

asyncio.run(wait())
print("[entrypoint] redis ready")
PY

echo "[entrypoint] waiting for Postgres…"
python - <<'PY'
import asyncio, os, sys
import asyncpg

async def wait():
    dsn = os.environ["POSTGRES_URI"]
    for _ in range(60):
        try:
            conn = await asyncpg.connect(dsn=dsn)
            await conn.close()
            return
        except Exception:
            await asyncio.sleep(1)
    sys.exit("Postgres never became ready")

asyncio.run(wait())
print("[entrypoint] postgres ready")
PY

echo "[entrypoint] running store / checkpointer migrations…"
python - <<'PY'
import asyncio, os
from langgraph.store.postgres.aio import AsyncPostgresStore
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

async def setup():
    async with AsyncPostgresStore.from_conn_string(
        os.environ["POSTGRES_URI"],
        index={"dims": 1536,
               "embed": "openai:text-embedding-3-small",
               "fields": ["text"]},
    ) as store:
        await store.setup()

    async with AsyncPostgresSaver.from_conn_string(
        os.environ["POSTGRES_URI"]
    ) as saver:
        await saver.setup()

asyncio.run(setup())
print("[entrypoint] migrations complete")
PY

# 1. build + start
docker compose up --build -d

# 2. service health
curl -s http://localhost:6333/healthz              # Qdrant → "healthz check passed"
docker exec o2c-redis redis-cli ping                # → PONG

# 3. collection created by setup()
curl -s http://localhost:6333/collections | jq '.result.collections[].name'
# → "ofbiz_o2c_memories"

# 4. collection schema (dims + distance)
curl -s http://localhost:6333/collections/ofbiz_o2c_memories | jq '.result.config.params.vectors'

# 5. smoke test — writes a memory then reads it back
docker compose exec agent python - <<'PY'
import asyncio
from agent_builder import MemoryHandles

async def main():
    async with MemoryHandles() as mem:
        ns = ("memories", "42")
        await mem.ltm_store.aput(ns, "pref-1", {"text": "prefers UPS over FedEx"})
        hits = await mem.ltm_store.asearch(ns, query="carrier preference", limit=3)
        for h in hits:
            print(h.key, round(h.score, 3), h.value)

asyncio.run(main())
PY
# → pref-1 0.8xx {'text': 'prefers UPS over FedEx'}

# 6. offline agent suite (stdlib unittest, no containers needed)
py -3 skills/testing/ofbiz-agents/tests/run.py

# 7. teardown
docker compose down          # keep volumes
docker compose down -v       # wipe Redis + Qdrant

exec "$@"


docker-compose.yml
--------------------

Full stack: agent + Redis + Postgres/pgvector. The offline test suites run on the host (stdlib unittest); a live DeepEval run is opt-in and needs a real stack.

yaml
name: o2c-agent

services:
  # ---------- Redis: short-term checkpoints ----------
  redis:
    image: redis:7.4-alpine
    container_name: o2c-redis
    command: ["redis-server", "--appendonly", "yes", "--save", "60", "1"]
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 10

  # ---------- Postgres + pgvector: long-term store ----------
  postgres:
    image: pgvector/pgvector:pg16
    container_name: o2c-postgres
    environment:
      POSTGRES_USER: ofbiz
      POSTGRES_PASSWORD: ofbiz
      POSTGRES_DB: ofbiz
    ports:
      - "5432:5432"
    volumes:
      - pg-data:/var/lib/postgresql/data
      - ./db/init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ofbiz -d ofbiz"]
      interval: 5s
      timeout: 3s
      retries: 10

# ---------- Qdrant: long-term vector store ----------
  qdrant:
    image: qdrant/qdrant:v1.19.0
    container_name: o2c-qdrant
    ports:
      - "6333:6333"   # HTTP API + dashboard
      - "6334:6334"   # gRPC
    volumes:
      - qdrant-data:/qdrant/storage
    environment:
      QDRANT__SERVICE__HTTP_PORT: "6333"
      QDRANT__SERVICE__GRPC_PORT: "6334"
      # QDRANT__SERVICE__API_KEY: ${QDRANT_API_KEY:-}   # uncomment to require auth
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:6333/healthz"]
      interval: 10s
      timeout: 5s
      retries: 10
    restart: unless-stopped

  # ---------- Agent ----------
  agent:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: o2c-agent
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy
    env_file: .env
    environment:
      REDIS_URL: redis://redis:6379/0
      POSTGRES_URI: postgresql://ofbiz:ofbiz@postgres:5432/ofbiz?sslmode=disable
      QDRANT_URL: http://qdrant:6333
      QDRANT_COLLECTION: ofbiz_o2c_memories_test   # isolated collection for tests
      PORT: "8000"
    ports:
      - "8000:8000"
    volumes:
      - ./memory.md:/app/memory.md:ro
      - ./skills:/app/skills:ro
      - qdrant-data:/qdrant/storage

    restart: unless-stopped

  # Tests are not a compose service: the offline suites are stdlib unittest and
  # resolve paths from the repository layout. Run them on the host from the repo
  # root instead:
  #   py -3 skills/testing/ofbiz-agents/tests/run.py

volumes:
  redis-data:
  pg-data:
Notes on the compose file

pgvector/pgvector:pg16 is the maintained image that already ships the vector extension.

condition: service_healthy + entrypoint.sh double-guard against race conditions.

Read-only mounts for memory.md and skills/ ensure the container can't accidentally mutate the skill catalogue.

11. Run It

# 1. one-time
cp .env.example .env
# edit .env with real keys

# 2. build + start stack
docker compose up --build

# 3. smoke test
curl -s http://localhost:8000/healthz
curl -s -X POST http://localhost:8000/chat \
  -H 'content-type: application/json' \
  -d '{"user_id":"42","message":"disappointed with the shipment delay for order #10024"}'

# 4. offline agent suite (stdlib unittest, no services)
py -3 skills/testing/ofbiz-agents/tests/run.py

# 5. tear down (keep volumes)
docker compose down

# 6. tear down + wipe memory
docker compose down -v

Expected logs on first up

o2c-redis      | Ready to accept connections
o2c-postgres   | database system is ready to accept connections
o2c-agent      | [entrypoint] redis ready
o2c-agent      | [entrypoint] postgres ready
o2c-agent      | [entrypoint] running store / checkpointer migrations…
o2c-agent      | [entrypoint] migrations complete
o2c-agent      | INFO: Uvicorn running on http://0.0.0.0:8000


12. Compose Topology Diagram

┌──────────────────────── docker network: o2c-agent ───────────────────────┐
│                                                                          │
│   ┌────────────┐      ┌────────────────────────┐      ┌──────────────┐  │
│   │   redis    │◄─────│        agent           │─────►│   postgres   │  │
│   │  :6379     │      │  FastAPI + LangGraph   │      │  pgvector    │  │
│   │  (threads) │      │  :8000                 │      │  :5432       │  │
│   └────────────┘      │  • deepagents          │      └──────────────┘  │
│                       │  • skills/ (ro)        │                        │
│                       │  • memory.md (ro)      │      ┌──────────────┐  │
│                       │  • tools/, subagents/  │─────►│  ofbiz API   │  │
│                       └────────────────────────┘      │  (external)  │  │
│                                                       └──────────────┘  │
│                                                                          │
│   ┌────────────────── (profile: test) ────────────────────────────────┐ │
│   │   deepeval ──► agent code ──► redis(db 1) + postgres              │ │
│   └───────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘

13. Operational Notes
Concern	Decision	Rationale
Image base	python:3.12-slim	Small, matches LangGraph's 3.11+ requirement
Pgvector image	pgvector/pgvector:pg16	Ships vector extension; no custom build
Migrations	In entrypoint.sh, not a sidecar	Single-shot, idempotent, no race with the app
Redis persistence	appendonly yes + save 60 1	Threads survive container restart
Postgres persistence	Named volume pg-data	Long-term memory survives down (but not down -v)
Secrets	.env file, never baked into image	Compose env_file + .dockerignore
Test isolation	Separate Redis DB + --profile test	No cross-contamination
Healthchecks	Redis ping, pg_isready, HTTP /healthz	depends_on: condition: service_healthy becomes meaningful
Read-only mounts	memory.md, skills/	Prevents accidental skill mutation from inside the container

14. CI Snippet (GitHub Actions)
# .github/workflows/ci.yml
name: o2c-agent-ci
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Compose up (services only)
        run: docker compose up -d redis postgres

      - name: Wait for healthy
        run: |
          for i in {1..30}; do
            [ "$(docker inspect -f '{{.State.Health.Status}}' o2c-postgres)" = "healthy" ] && break
            sleep 2
          done

      - name: Build agent image
        run: docker compose build agent

      - name: Run offline agent suite
        run: python -m unittest discover -s skills/testing/ofbiz-agents/tests -t skills/testing/ofbiz-agents/tests -v

      - name: Tear down
        if: always()
        run: docker compose down -v


15. Deployment Checklist

cp .env.example .env and populate API keys.

docker compose build — confirms requirements.txt pins resolve.

docker compose up -d — first boot runs Postgres init SQL + setup() migrations.

curl /healthz returns {"ok": true} within ~30s.

py -3 skills/testing/ofbiz-agents/tests/run.py - the offline agent suite is green (live DeepEval is opt-in behind RUN_AGENT_EVALS=1).

docker compose down → up — confirms Redis and Postgres persistence survive restart.

Rotate secrets by editing .env and docker compose up -d --force-recreate agent.

This gives you a single-command reproducible stack where the agent, its skills, its memory configuration, and its evaluation harness are all containerised and wired together — no host-side Python or database setup required. 