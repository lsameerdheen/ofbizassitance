---
name: ofbiz-assistant-local-docker
description: >
  Local Docker deployment engineering skill for the OFBiz Assistant platform.
  Use when the user asks to deploy, verify, restart, containerize, or roll back
  any OFBiz Assistant component (OFBiz ERP, PostgreSQL, Redis, Qdrant, llama
  decision server, ofbiz-mcp, ofbiz-knowledge, domain agents, assistant,
  ofbiz-agent-frontend, LiteLLM proxy) to a Local Docker / Docker Compose
  environment. All source code is cloned from GitHub repositories — never from
  local host paths. Enforces .env loading, approval gates for installs and git,
  secret hygiene, named volumes, idempotency, and per-task verification.
license: MIT
version: 1.8.0
metadata:
  author: ameersoftware
  owner: lsameerdheen
  domain: ofbiz-assistant
  platform: local-docker
  tags:
    - deployment
    - docker
    - docker-compose
    - ofbiz
    - containerization
  components:
    - ofbiz-erp
    - postgres
    - redis
    - qdrant
    - llama-decision-server
    - ofbiz-mcp
    - ofbiz-knowledge
    - domain-agents
    - assistant
    - ofbiz-agent-frontend
    - litellm-proxy
  infrastructure-components:
    - postgres      # OFBiz ERP database
    - redis         # context management (sessions, conversation state, cache)
    - qdrant        # vector database (embeddings for knowledge / RAG)
  required-tools: [docker, docker-compose, git]
  optional-tools: [cuda, nvidia-container-toolkit, podman]
  host-run-tools: []
  env-file:
    path: .env
    used-by: [local-docker]
    pod-side-keys:
      - POSTGRES_USER
      - POSTGRES_PASSWORD
      - OFBIZ_USER
      - OFBIZ_PASSWORD
      - OFBIZ_API_KEY
      - REDIS_PASSWORD
      - QDRANT_API_KEY
      - LITELLM_MASTER_KEY
      - UI_USERNAME
      - UI_PASSWORD
      - NVIDIA_API_KEY
      - PRISMA_HEALTH_WATCHDOG_ENABLED
      - USE_PRISMA_MIGRATE
      - DISABLE_SCHEMA_UPDATE
      - PYTHONUTF8
      - OFBIZ_MODE
      - OFBIZ_BASE_URL
      - REDIS_URL
      - QDRANT_URL
      - QDRANT_COLLECTION
      - MCP_BASE_URL
      - SYSTEMONE_API_URL
      - SYSTEMONE_API_KEY
      - AGENT_MODEL
  secret-env-vars:
    - GITHUB_PAT
    - NVIDIA_API_KEY
    - POSTGRES_PASSWORD
    - OFBIZ_PASSWORD
    - OFBIZ_API_KEY
    - REDIS_PASSWORD
    - QDRANT_API_KEY
    - LITELLM_MASTER_KEY
    - UI_USERNAME
    - UI_PASSWORD
  triggers:
    - deploy ofbiz locally
    - local docker deployment
    - docker compose deployment
    - load dotenv
    - restart local containers
    - containerize agent
    - deploy litellm locally
    - litellm ui
    - deploy redis
    - deploy qdrant
    - rollback local deployment
  approval-gates:
    - install-dependencies
    - git-commit-push
  sections:
    instructions: "## Instructions"
    examples: "## Examples"
  examples:
    - "Deploy the OFBiz ERP locally with Docker"
    - "Deploy Redis and Qdrant for the OFBiz Assistant locally"
    - "Deploy LiteLLM proxy with UI enabled on port 4000"
    - "Restart the local containers"
    - "Roll back the last local Docker deployment"
  allowed-tools: Read, Write, Edit, Bash, Glob, Grep
  repositories:
    - name: erp
      url: github.com/lsameerdheen/erp
      branch: MSM
      contents: OFBiz framework source (framework/, applications/, etc.)
    - name: ofbizassitance
      url: github.com/lsameerdheen/ofbizassitance
      branch: master
      contents: >-
        agents/<domain>/, ofbiz-agent-frontend/, ofbiz-mcp/, ofbiz-knowledge/,
        assistant/
---

# SKILL: OFBiz Assistant — Local Docker Deployment

## 0. METADATA (visible summary)

| Field | Value |
| :--- | :--- |
| **Name** | `ofbiz-assistant-local-docker` |
| **Version** | `1.8.0` |
| **Author** | `ameersoftware` |
| **Owner** | `lsameerdheen` |
| **License** | `MIT` |
| **Platform** | Local Docker (`docker compose`) |
| **Tags** | deployment, docker, docker-compose, ofbiz, containerization |
| **Components** | `ofbiz-erp`, `postgres`, `redis`, `qdrant`, `llama-decision-server`, `ofbiz-mcp`, `ofbiz-knowledge`, `domain-agents`, `assistant`, `ofbiz-agent-frontend`, `litellm-proxy` |
| **Infrastructure** | `postgres` (ERP DB), `redis` (context management), `qdrant` (vector DB) |
| **Required tools** | `docker`, `docker-compose`, `git` |
| **Optional tools** | `cuda`, `nvidia-container-toolkit`, `podman` |
| **Host-run tools** | none — Java/Node/gradlew run **inside containers only** |
| **Env file** | `.env` (git-ignored; required before deploy) |
| **Secret env vars** | `GITHUB_PAT`, `NVIDIA_API_KEY`, `POSTGRES_PASSWORD`, `OFBIZ_PASSWORD`, `OFBIZ_API_KEY`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD` |
| **Approval gates** | install dependencies, git commit/push |
| **Allowed tools** | `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep` |
| **Source repo (ERP)** | `github.com/lsameerdheen/erp` @ `MSM` |
| **Source repo (Assistant)** | `github.com/lsameerdheen/ofbizassitance` @ `master` |
| **LiteLLM UI** | enabled, externally exposed (`http://localhost:4000/ui`) |

## 1. RULES (apply to every task)

* **R1 – Approval gate (install / destructive):** Execute only environment-related deployment activities. If any dependency (software, library, CLI, CUDA, etc.) is missing, **stop and ask for approval** before installing. Never auto-install.
* **R2 – Approval gate (git):** Do **not** `git commit` or `git push` until the user explicitly approves. Show the diff and proposed commit message first.
* **R3 – Secrets:** Never write tokens, PATs, API keys, or DB passwords in plaintext into prompts, compose files, or code. Reference them from `.env` (git-ignored). Never print secret values in output — reference by name/key only.
* **R4 – Idempotency:** Before creating a resource (container, compose service, volume, network), check if it already exists. If it exists, reuse or patch it — do not create duplicates.
* **R5 – Verification:** Every deployment task ends with a health check / smoke test and a report of the endpoint/URL.
* **R6 – Rollback:** Record the resource names created. If a task fails, report the failing step and the resources created so they can be rolled back.
* **R7 – Scope:** Do **not** run `oc` or cloud CLI commands in this skill. No OpenShift/cloud login values (`OC_TOKEN`, `OC_SERVER`) are required.
* **R8 – No host-side runtime:** Do **not** run `gradlew`, `java`, `node`, or `npm` on the host. All builds and runtimes happen inside containers. Host only runs `docker`, `docker compose`, and `git`.
* **R9 – GitHub-only source:** All source code — OFBiz framework and all assistant components — is cloned from the GitHub repositories listed in §2.1. **Never** read, copy, build, or run source from a local host directory (e.g., `D:\...`). Working directories hold only cloned repos, generated Dockerfiles, compose files, and build outputs.
* **R10 – Stateful data volumes:** Postgres, Redis, and Qdrant hold state. Always use named Docker volumes (`pgdata`, `redisdata`, `qdrantdata`). Never deploy them with ephemeral storage.
* **R11 – LiteLLM UI exposure:** The LiteLLM proxy UI must be enabled and reachable at `http://localhost:4000/ui`. Credentials and master key come from `UI_USERNAME`, `UI_PASSWORD`, and `LITELLM_MASTER_KEY` via `.env` — never inline in `docker-compose.yml` (R3).
* **R12 – `.env` first:** Load `.env` if present. If `.env` is missing or any required pod-side key is empty, **ask the user** for the missing values before deploying. Every `docker compose` command uses `--env-file .env`.

## 2. SOURCE REPOSITORIES, CONFIG & PREREQUISITES

### 2.1 Source repositories (clone these; do not use local paths)

| Repo | URL | Branch | Contents |
| :--- | :--- | :--- | :--- |
| **erp** | `github.com/lsameerdheen/erp` | `MSM` | OFBiz framework (`framework/`, `applications/`, `gradlew`, etc.) |
| **ofbizassitance** | `github.com/lsameerdheen/ofbizassitance` | `master` | `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/` |

Clone with `$GITHUB_PAT` over HTTPS (R3) into a fresh working directory:

```bash
git clone -b MSM    https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/erp.git
git clone -b master https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/ofbizassitance.git
```

Always `git pull --ff-only` before building so the deployment uses the latest committed source.

### 2.2 Prerequisites check (run first)

* `git` available; both repos accessible; `$GITHUB_PAT` available in env or prompt.
* `docker` engine running; `docker compose` (v2) available.
* `nvidia-container-toolkit` + GPU only if the llama container will use CUDA (otherwise CPU fallback).
* No host Java/Node/gradlew required.
* `.env` present **or** user provides missing values (R12).

If any required tool is missing → apply R1.

### 2.3 Configuration flow (`.env`)

* `.env` in the working directory holds all pod-side keys (§2.4).
* If `.env` is present and all required pod-side keys are non-empty → use it.
* If `.env` is missing or any required key is empty → **ask the user** for the missing values, write `.env` (git-ignored), then proceed.
* Every `docker compose` command uses `--env-file .env`.

### 2.4 Pod-side keys (in `.env`)

```text
POSTGRES_USER, POSTGRES_PASSWORD, OFBIZ_USER, OFBIZ_PASSWORD,
OFBIZ_API_KEY, REDIS_PASSWORD, QDRANT_API_KEY, LITELLM_MASTER_KEY,
UI_USERNAME, UI_PASSWORD, NVIDIA_API_KEY,
PRISMA_HEALTH_WATCHDOG_ENABLED, USE_PRISMA_MIGRATE,
DISABLE_SCHEMA_UPDATE, PYTHONUTF8, OFBIZ_MODE, OFBIZ_BASE_URL,
REDIS_URL, QDRANT_URL, QDRANT_COLLECTION, MCP_BASE_URL,
SYSTEMONE_API_URL, SYSTEMONE_API_KEY, AGENT_MODEL
```

**Verification (names only — R3):**

```bash
grep -E '^[A-Z0-9_]+=.+' .env | cut -d= -f1 | sort
```

Missing/empty key → stop and ask the user (R1/R3/R12).

## 3. LOCAL DOCKER DEPLOYMENT STEPS

All components run as containers on one Docker network. Working folder (e.g., `deploy/local/`) holds cloned repos, Dockerfiles, `docker-compose.yml`, and `.env` (git-ignored).

### 3.1 Infrastructure containers (`postgres`, `redis`, `qdrant`)

#### 3.1.1 PostgreSQL
* Service `postgres` from official `postgres:16` image.
* Env from `.env`: `POSTGRES_USER`, `POSTGRES_PASSWORD`.
* Init script creates DBs `OFBIZ_DB_NAME`/`OFBIZ_DB_OLAP_NAME`/`OFBIZ_DB_TENANT_NAME` (UTF8, `template0`) and grants ALL to `ofbiz`.
* Internal DNS name: `postgres:${OFBIZ_DB_PORT}`.
* Named volume `pgdata` (R10).

#### 3.1.2 Redis (context management)
* Service `redis` from official `redis:7` image (or `redis/redis-stack-server` if RedisJSON/RediSearch are needed).
* `--requirepass ${REDIS_PASSWORD}`; never run without auth (R3).
* Internal DNS name: `redis:${REDIS_PORT}`.
* Named volume `redisdata` (R10) with AOF (`--appendonly yes`).
* Used by: `assistant/` and `ofbiz-mcp/` for session state, conversation context, and caching.

#### 3.1.3 Qdrant (vector database)
* Service `qdrant` from official `qdrant/qdrant:latest` image.
* Internal DNS name: `qdrant:${QDRANT_PORT}` (HTTP) / `qdrant:6334` (gRPC).
* `QDRANT__SERVICE__API_KEY=${QDRANT_API_KEY}` (R3).
* Named volume `qdrantdata` (R10) at `/qdrant/storage`.
* Used by: `ofbiz-knowledge/`, domain agents, and `assistant/` for embeddings and RAG retrieval.

### 3.2 OFBiz ERP container (built from `erp@MSM`)

* Clone `lsameerdheen/erp@MSM` (§2.1) into the working directory.
* Build a Dockerfile whose `COPY` source is the cloned repo. During image build it runs `gradlew cleanAll loadAll`; the container entrypoint runs `gradlew ofbiz`.
* Update `framework/entity/config/entityengine.xml` datasources `localpostgres{,olap,tenant}` → `jdbc:postgresql://${OFBIZ_DB_HOST}:${OFBIZ_DB_PORT}/<db>`, user `${POSTGRES_USER}` (password `${POSTGRES_PASSWORD}`).
* If committed back to `erp@MSM`, show diff and get approval (R2) first; otherwise apply only in the build context.
* Expose HTTP/HTTPS ports on the compose network (`8080`, `8443`).
* Depends on `postgres` (`depends_on` + healthcheck).

### 3.3 llama decision-server container

* Image with `llama-server-cuda` (or CPU `llama-server` fallback if CUDA is not approved — R1).
* Run:
  ```bash
  llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192
  ```
  exposed on `0.0.0.0:9931`.
* GPU access via compose `deploy.resources` / `--gpus` only if approved.
* Smoke test a `choice`/`noul`/`score` request to `http://llama:9931`.

### 3.4 Application containers & LiteLLM proxy (from `ofbizassitance@master`)

For each of `ofbiz-mcp/`, `ofbiz-knowledge/`, `agents/<domain>/`, `assistant/`, `ofbiz-agent-frontend/`, and `litellm-proxy/`:

* Build a Docker image from the cloned repo folder (multi-stage if a Dockerfile exists; otherwise generate one).
* Every container that reads pod-side keys declares `env_file: .env`.
* No hardcoded values in `docker-compose.yml`; use `${VAR}` interpolation from `.env`.
* Set `OFBIZ_MODE=remote` because OFBiz is a sibling container.
* Publish host ports only for UI-facing components (frontend, LiteLLM UI at `4000`).

**LiteLLM proxy container (with UI, per R11):**
* Image: `ghcr.io/berriai/litellm:main-latest`
* Mount `litellm-proxy/config.yaml`.
* Command: `--config /app/config.yaml --port 4000`.
* Expose port `4000` so UI is reachable at `http://localhost:4000/ui`.

**Example `docker-compose.yml` snippet:**

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7
    command: ["redis-server", "--requirepass", "${REDIS_PASSWORD}", "--appendonly", "yes"]
    volumes:
      - redisdata:/data

  qdrant:
    image: qdrant/qdrant:latest
    environment:
      QDRANT__SERVICE__API_KEY: ${QDRANT_API_KEY}
    volumes:
      - qdrantdata:/qdrant/storage

  ofbiz-mcp:
    build: ./ofbizassitance/ofbiz-mcp
    env_file: .env
    environment:
      OFBIZ_MODE: ${OFBIZ_MODE}
      OFBIZ_BASE_URL: http://ofbiz:8080
      OFBIZ_USER: ${OFBIZ_USER}
      OFBIZ_PASSWORD: ${OFBIZ_PASSWORD}
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0

  assistant:
    build: ./ofbizassitance/assistant
    env_file: .env
    environment:
      OFBIZ_BASE_URL: http://ofbiz:8080
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
      QDRANT_URL: http://qdrant:6333
      QDRANT_API_KEY: ${QDRANT_API_KEY}
      LITELLM_BASE_URL: http://litellm:4000

  litellm:
    image: ghcr.io/berriai/litellm:main-latest
    command: ["--config", "/app/config.yaml", "--port", "4000"]
    env_file: .env
    environment:
      UI_USERNAME: ${UI_USERNAME}
      UI_PASSWORD: ${UI_PASSWORD}
      LITELLM_MASTER_KEY: ${LITELLM_MASTER_KEY}
      NVIDIA_API_KEY: ${NVIDIA_API_KEY}
      PRISMA_HEALTH_WATCHDOG_ENABLED: ${PRISMA_HEALTH_WATCHDOG_ENABLED}
      USE_PRISMA_MIGRATE: ${USE_PRISMA_MIGRATE}
      DISABLE_SCHEMA_UPDATE: ${DISABLE_SCHEMA_UPDATE}
      PYTHONUTF8: ${PYTHONUTF8}
    ports:
      - "4000:4000"

volumes:
  pgdata:
  redisdata:
  qdrantdata:
```

### 3.5 Start, verify, report

1. Confirm `.env` present and required keys non-empty (§2.4) — if missing, ask user (R12).
2. Run `docker compose --env-file .env up -d --build`.
3. Run `docker compose ps` — confirm every service is `Up` / `healthy`.
4. Smoke tests:
   ```bash
   redis-cli -h redis -a "$REDIS_PASSWORD" ping   # → PONG
   curl -s "$QDRANT_URL/healthz"                 # → ok
   curl -s "$LITELLM_BASE_URL/health"            # → ok (UI at http://localhost:4000/ui)
   ```
   Confirm `ofbiz-mcp` reaches `ofbiz`; `assistant` reaches `redis`, `qdrant`, `ofbiz`, `llama`, and `litellm`.
5. Report using §4 format.

### 3.6 Local Docker rollback

```bash
docker compose --env-file .env down -v
```

Stops and removes containers, networks, and named volumes (`pgdata`, `redisdata`, `qdrantdata`). Warn that Redis/Qdrant/Postgres state is destroyed.

## 4. REPORTING FORMAT

For every task, report:
* **(a)** Platform: Local Docker
* **(b)** Config source: `.env` loaded / prompted
* **(c)** Repos cloned (name / branch / commit SHA)
* **(d)** Prerequisites missing + approval status
* **(e)** Resources created (containers, volumes, networks, exposed ports)
* **(f)** Smoke tests (Redis `PING`, Qdrant `/healthz`, LiteLLM `/health`)
* **(g)** LiteLLM UI URL (`http://localhost:4000/ui`; credentials by reference only — R3)
* **(h)** Commit SHA if any
* **(i)** Rollback command (`docker compose --env-file .env down -v`)

## Instructions

1. **Config load (.env):** Check `.env` in the working directory. If present and all pod-side keys are non-empty → use it. If missing or empty → prompt the user, write `.env` (git-ignored), then proceed (R12).
2. **Clone repos from GitHub (§2.1)** — never use local host paths (R9).
3. **Prerequisites check (§2.2).** If anything is missing, stop and ask for approval (R1).
4. **Deploy in dependency order:** `postgres`, `redis`, `qdrant` → `ofbiz` → `llama` → application components & `litellm`.
5. **Host tool discipline:** Run only `docker`, `docker compose`, and `git` on the host (R8).
6. **Persistence:** Use named volumes for Postgres, Redis, and Qdrant (R10).
7. **LiteLLM:** Wire env vars from `.env`; expose port `4000` for `/ui` (R11).
8. **Approval gates:** Pause at installs (R1) and `git commit`/`push` (R2).
9. **Verify** every component with smoke tests (R5) and **report** using §4.

### Guardrails
* Never deploy before `.env` is loaded and verified (R12).
* Never run `oc` commands in this skill (R7).
* Never run host-side `gradlew`/`java`/`node`/`npm` (R8).
* Never read/copy/build source from a local host path (R9).
* Never hardcode or print secret values (R3).
* Never deploy Redis/Qdrant/Postgres with ephemeral storage (R10).

## Examples

### Example 1 — Local Docker, `.env` present
> **User:** "Deploy the OFBiz ERP locally with Docker."
> **Assistant:** "I found `.env` in the working directory and all required pod-side keys are present. I'll clone `erp@MSM` into `deploy/local/erp/` and run `docker compose --env-file .env up -d --build`. Proceeding?"

### Example 2 — Local Docker, `.env` missing
> **User:** "Deploy the OFBiz Assistant locally."
> **Assistant:** "`.env` is missing. Please provide the pod-side values (`POSTGRES_PASSWORD`, `OFBIZ_USER`, `OFBIZ_PASSWORD`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD`, `NVIDIA_API_KEY`, …) or drop a `.env` file here."

### Example 3 — Verification & Rollback
> **User:** "Restart the local containers."
> **Assistant:** "Local Docker (`.env` loaded): `postgres` up, `redis` up (`PING`→`PONG`), `qdrant` up (`/healthz`→`ok`), `ofbiz` up, `llama` up, `litellm` up (`/health`→`ok`, UI at `http://localhost:4000/ui`). Rollback: `docker compose --env-file .env down -v`."