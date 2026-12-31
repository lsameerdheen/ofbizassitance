---
name: ofbiz-assistant-deployment
description: >
  Deployment engineering skill for the OFBiz Assistant platform. Use when the
  user asks to deploy, verify, restart, containerize, or roll back any OFBiz
  Assistant component (OFBiz ERP, PostgreSQL, Redis, Qdrant, llama decision
  server, ofbiz-mcp, ofbiz-knowledge, domain agents, assistant,
  ofbiz-agent-frontend, LiteLLM proxy) to a Local Docker environment or
  OpenShift. All source code is cloned from GitHub repositories — never from
  local host paths. Enforces platform choice, approval gates for installs and
  git, secret hygiene, idempotency, and per-task verification. OpenShift/cloud
  connection values ($OC_TOKEN/$OC_SERVER) come from the environment or a
  user prompt — never from .env.
license: MIT
version: 1.8.0
metadata:
  author: ameersoftware
  owner: lsameerdheen
  domain: ofbiz-assistant
  platforms: [local-docker, openshift]
  tags:
    - deployment
    - docker
    - openshift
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
  required-tools: [docker, docker-compose, oc, git]
  optional-tools: [cuda, nvidia-container-toolkit, podman]
  host-run-tools: []
  env-file:
    path: .env
    used-by: [local-docker]
    openshift-shell-env:
      # Must already be in the shell env OR the skill prompts the user
      # (OpenShift/cloud only — NOT read from .env; NEVER put in a Secret)
      - OC_TOKEN
      - OC_SERVER
      # Optional, derived or defaulted; prompted only if needed
      - OC_NAMESPACE
      - OC_PROJECT
      - OC_APPS_DOMAIN
      - OC_IMAGE_REGISTRY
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
  openshift-secrets-file:
    path: openshift/secrets.yaml
    template: openshift/secrets.yaml.template
    apply-command: oc apply -f openshift/secrets.yaml -n $OC_NAMESPACE
    resources:
      - { name: ofbiz-db-secret,  used-by: [postgres, ofbiz], keys: [POSTGRES_USER, POSTGRES_PASSWORD] }
      - { name: ofbiz-app-secret, used-by: [ofbiz-mcp, assistant, domain-agents], keys: [OFBIZ_USER, OFBIZ_PASSWORD] }
      - { name: redis-secret,     used-by: [redis, assistant, ofbiz-mcp, domain-agents], keys: [REDIS_PASSWORD] }
      - { name: qdrant-secret,    used-by: [qdrant, ofbiz-knowledge, assistant], keys: [QDRANT_API_KEY] }
      - { name: systemone-secret, used-by: [assistant, domain-agents], keys: [SYSTEMONE_API_KEY] }
      - { name: litellm-secret,   used-by: [litellm], keys: [UI_USERNAME, UI_PASSWORD, LITELLM_MASTER_KEY, NVIDIA_API_KEY, PRISMA_HEALTH_WATCHDOG_ENABLED, USE_PRISMA_MIGRATE, DISABLE_SCHEMA_UPDATE, PYTHONUTF8] }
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
    - deploy ofbiz
    - deploy ofbiz assistant
    - local docker deployment
    - docker compose deployment
    - openshift deployment
    - openshift secrets
    - oc login
    - load dotenv
    - restart containers
    - restart pods
    - scale pods
    - containerize agent
    - deploy litellm
    - litellm ui
    - deploy redis
    - deploy qdrant
    - rollback deployment
  approval-gates:
    - install-dependencies
    - git-commit-push
  sections:
    instructions: "## Instructions"
    examples: "## Examples"
  examples:
    - "Deploy the OFBiz ERP locally with Docker"
    - "Deploy the OFBiz ERP to OpenShift"
    - "Apply the OpenShift secrets"
    - "Deploy Redis and Qdrant for the OFBiz Assistant"
    - "Deploy LiteLLM proxy with UI enabled"
    - "Roll back the last deployment"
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

# SKILL: OFBiz Assistant Deployment Engineering

## 0. METADATA (visible summary)

| Field | Value |
| :--- | :--- |
| **Name** | `ofbiz-assistant-deployment` |
| **Version** | `1.8.0` |
| **Author** | `ameersoftware` |
| **Owner** | `lsameerdheen` |
| **License** | `MIT` |
| **Platforms** | Local Docker, OpenShift |
| **Tags** | deployment, docker, openshift, ofbiz, containerization |
| **Components** | `ofbiz-erp`, `postgres`, `redis`, `qdrant`, `llama-decision-server`, `ofbiz-mcp`, `ofbiz-knowledge`, `domain-agents`, `assistant`, `ofbiz-agent-frontend`, `litellm-proxy` |
| **Infrastructure** | `postgres` (ERP DB), `redis` (context management), `qdrant` (vector DB) |
| **Required tools** | `docker`, `docker-compose`, `oc`, `git` |
| **Optional tools** | `cuda`, `nvidia-container-toolkit`, `podman` |
| **Host-run tools** | none — Java/Node/gradlew run **inside containers only** |
| **Env file** | `.env` (Local Docker only; git-ignored) |
| **OpenShift shell env** | `$OC_TOKEN`, `$OC_SERVER` (from env or user prompt — never in `.env`) |
| **Secret env vars** | `GITHUB_PAT`, `NVIDIA_API_KEY`, `POSTGRES_PASSWORD`, `OFBIZ_PASSWORD`, `OFBIZ_API_KEY`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD` |
| **Approval gates** | install dependencies, git commit/push |
| **Sections** | `## Instructions`, `## Examples` |
| **Allowed tools** | `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep` |
| **Source repo (ERP)** | `github.com/lsameerdheen/erp` @ `MSM` |
| **Source repo (Assistant)** | `github.com/lsameerdheen/ofbizassitance` @ `master` |
| **LiteLLM UI** | enabled, externally exposed (port 4000 local / Route on OpenShift) |
| **OpenShift secrets file** | `openshift/secrets.yaml` (template: `openshift/secrets.yaml.template`) |

---

## 1. RULES (apply to every task)

- **R1 – Platform:** Before starting, ask the user to choose the deployment platform: **Local Docker** or **OpenShift** (or any approved cloud). If the chosen cloud platform is not approved, default to **Local Docker**.
- **R2 – Approval gate (install / destructive):** Execute only environment-related deployment activities. If any dependency (software, library, CLI, CUDA, etc.) is missing, **stop and ask for approval** before installing. Never auto-install.
- **R3 – Approval gate (git):** Do **not** `git commit` or `git push` until the user explicitly approves. Show the diff and proposed commit message first.
- **R4 – Secrets:** Never write tokens, PATs, API keys, or DB passwords in plaintext into prompts, manifests, or code. Reference them from environment variables, OpenShift `Secret`s, or `.env` files that are git-ignored. Never print secret values in output — reference by name/key only.
- **R5 – Idempotency:** Before creating a resource (container, compose service, build, deployment, service, route, secret), check if it already exists. If it exists, reuse or patch it — do not create duplicates.
- **R6 – Verification:** Every deployment task ends with a health check / smoke test and a report of the endpoint/URL.
- **R7 – Rollback:** Record the resource names created. If a task fails, report the failing step and the resources created so they can be rolled back.
- **R8 – Scope:** Local Docker and OpenShift paths are separate. Do not run `oc` commands when Local Docker is selected, and do not run `docker compose` when OpenShift is selected.
- **R9 – No host-side runtime:** In the Local Docker path, do **not** run `gradlew`, `java`, `node`, or `npm` on the host. All builds and runtimes happen inside containers. Host only runs `docker`, `docker compose`, and `git`.
- **R10 – GitHub-only source:** All source code — OFBiz framework and all assistant components — is cloned from the GitHub repositories listed in §2.1. **Never** read, copy, build, or run source from a local host directory (e.g., `D:\...`). Working directories hold only cloned repos, generated Dockerfiles, compose files, manifests, and build outputs.
- **R11 – Stateful data volumes:** Redis and Qdrant hold state (context, vectors). In Local Docker, use named volumes; in OpenShift, use PersistentVolumeClaims. Never deploy them with ephemeral storage in production-like use.
- **R12 – LiteLLM UI exposure:** The LiteLLM proxy UI must be enabled and reachable externally. Default port is `4000`; UI is served at `/ui`. Credentials and master key come from `UI_USERNAME`, `UI_PASSWORD`, and `LITELLM_MASTER_KEY` via `.env` (Local Docker) or the `litellm-secret` (OpenShift, §4.0) — never inline in manifests (R4). Change default credentials before any non-demo use.
- **R13 – OpenShift secrets file is the single source:** All in-cluster secrets for OpenShift live in `openshift/secrets.yaml` (§4.0). Every Deployment references these Secret names; never create ad-hoc secrets inline or duplicate values in manifests. Never commit real values.
- **R14 – `.env` first (Local Docker only):** For Local Docker, load `.env` if present. If `.env` is missing or any required pod-side key is empty, **ask the user** for the missing values before deploying. On OpenShift, `.env` is **not** read by `oc`; pod-side values flow through `openshift/secrets.yaml` (§4.0).
- **R15 – OC connection from env or user prompt (OpenShift/cloud only):** `OC_TOKEN` and `OC_SERVER` must be present in the shell environment (`$OC_TOKEN`, `$OC_SERVER`) when OpenShift (or any cloud platform) is selected. They are **never** read from `.env`, **never** stored in a k8s `Secret`, and **never** injected into pods. If missing, **stop and ask the user to enter them** (masked input recommended) before running any `oc` command. Local Docker does **not** require OC values.

---

## 2. SOURCE REPOSITORIES, CONFIG & PREREQUISITES

### 2.1 Source repositories (clone these; do not use local paths)

| Repo | URL | Branch | Contents |
| :--- | :--- | :--- | :--- |
| **erp** | `github.com/lsameerdheen/erp` | `MSM` | OFBiz framework (`framework/`, `applications/`, `gradlew`, etc.) |
| **ofbizassitance** | `github.com/lsameerdheen/ofbizassitance` | `master` | `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/` |

Clone with `$GITHUB_PAT` over HTTPS (R4) into a fresh working directory:

```bash
git clone -b MSM    https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/erp.git
git clone -b master https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/ofbizassitance.git
```

Always `git pull --ff-only` before building so the deployment uses the latest committed source.

### 2.2 Prerequisites check (run first)

**Common:** `git` available; both repos accessible; `$GITHUB_PAT` available in env or prompt.

**If Local Docker:**
- `docker` engine running; `docker compose` (v2) available.
- `nvidia-container-toolkit` + GPU only if the llama container will use CUDA (otherwise CPU fallback).
- No host Java/Node/gradlew required.
- `.env` present **or** user provides missing values (R14).
- **No OC values needed.**

**If OpenShift:**
- `oc` CLI available; `docker` available for building images.
- CUDA node / GPU support only if OpenShift llama task is selected.
- A default StorageClass available for Redis/Qdrant PVCs.
- **`$OC_TOKEN` and `$OC_SERVER` present in shell env, or user prompted for them (R15).**
- `openshift/secrets.yaml` prepared (§4.0).

If any required tool is missing → apply R2. Confirm the OpenShift project/namespace and list existing resources (`oc get all`) before any change. Apply R5.

### 2.3 Configuration flow (per platform)

**Local Docker — `.env` (R14):**
- `.env` in the working directory holds pod-side keys (§2.4).
- If `.env` is present and all required pod-side keys are non-empty → use it.
- If `.env` is missing or any required key is empty → **ask the user** for the missing values, write `.env` (git-ignored), then proceed.
- Every `docker compose` command uses `--env-file .env`.
- **No OC values required** — skip §4.0 entirely.

**OpenShift / any cloud — env vars + Secret (R13, R15):**
- **Connection:** expect `$OC_TOKEN` and `$OC_SERVER` in the shell. If either is unset, prompt the user:
  > "OpenShift login required. Please enter:
  > - `OC_TOKEN` (masked)
  > - `OC_SERVER` (e.g., `https://api.<cluster>.p1.openshiftapps.com:6443`)"
  Set them for the session only:
  ```bash
  export OC_TOKEN='<user-entered-token>'
  export OC_SERVER='<user-entered-server>'
  ```
  Do not echo the token; do not write to `.env`.
- **Pod-side values:** collected from the user's `.env` (if present) or prompted, then written into `openshift/secrets.yaml` (git-ignored with real values) and applied via `oc apply`.
- **Optional derived values** (`OC_NAMESPACE`, `OC_PROJECT`, `OC_APPS_DOMAIN`, `OC_IMAGE_REGISTRY`): derive from `OC_SERVER` if unset; defaults:
  - `OC_NAMESPACE="${OC_NAMESPACE:-${OC_PROJECT:-ofbiz-assistant}}"`
  - `OC_APPS_DOMAIN=apps.<cluster-domain>` (derived from `OC_SERVER`)
  - `OC_IMAGE_REGISTRY=image-registry.openshift-image-registry.svc:5000`
  Prompt only if a value cannot be derived.

### 2.4 Pod-side keys (consumed by containers; same names in `.env` and Secrets)

```text
POSTGRES_USER, POSTGRES_PASSWORD, OFBIZ_USER, OFBIZ_PASSWORD,
OFBIZ_API_KEY, REDIS_PASSWORD, QDRANT_API_KEY, LITELLM_MASTER_KEY,
UI_USERNAME, UI_PASSWORD, NVIDIA_API_KEY,
PRISMA_HEALTH_WATCHDOG_ENABLED, USE_PRISMA_MIGRATE,
DISABLE_SCHEMA_UPDATE, PYTHONUTF8, OFBIZ_MODE, OFBIZ_BASE_URL,
REDIS_URL, QDRANT_URL, QDRANT_COLLECTION, MCP_BASE_URL,
SYSTEMONE_API_URL, SYSTEMONE_API_KEY, AGENT_MODEL
```

**Verification (names only — R4):**

```bash
# Local Docker
grep -E '^[A-Z0-9_]+=.+' .env | cut -d= -f1 | sort

# OpenShift
oc get secret -n "$OC_NAMESPACE" -l app.kubernetes.io/part-of=ofbiz-assistant
```

Missing/empty key → stop and ask the user (R2/R4/R14).

---

## 3. LOCAL DOCKER DEPLOYMENT PATH

*(used when Local Docker is selected, or cloud is not approved)*

All components run as containers on one Docker network. Working folder (e.g., `deploy/local/`) holds cloned repos, Dockerfiles, `docker-compose.yml`, and `.env` (git-ignored). Source comes from §2.1 (R10). **All `docker compose` commands use `--env-file .env`** (R14).

### 3.1 Infrastructure containers (`postgres`, `redis`, `qdrant`)

#### 3.1.1 PostgreSQL
- Service `postgres` from official `postgres` image.
- Env from `.env`: `POSTGRES_USER`, `POSTGRES_PASSWORD`.
- Init script creates DBs `OFBIZ_DB_NAME`/`OFBIZ_DB_OLAP_NAME`/`OFBIZ_DB_TENANT_NAME` (UTF8, template0) and grants ALL to `ofbiz`.
- Internal DNS name: `postgres:${OFBIZ_DB_PORT}`.
- Named volume `pgdata` (R11).

#### 3.1.2 Redis (context management)
- Service `redis` from official `redis` image (or `redis/redis-stack-server` if RedisJSON/RediSearch are needed).
- `--requirepass $REDIS_PASSWORD` (or `REDIS_ARGS` env); never run without auth (R4).
- Internal DNS name: `redis:${REDIS_PORT}`.
- Named volume `redisdata` (R11) with AOF (`--appendonly yes`).
- Used by: `assistant/` and `ofbiz-mcp/` for session state, conversation context, caching. Wired via `REDIS_URL` (from `.env`).

#### 3.1.3 Qdrant (vector database)
- Service `qdrant` from official `qdrant/qdrant` image.
- Internal DNS name: `qdrant:${QDRANT_PORT}` (HTTP) / `qdrant:6334` (gRPC).
- `QDRANT__SERVICE__API_KEY=$QDRANT_API_KEY` (recommended; R4).
- Named volume `qdrantdata` (R11) at `/qdrant/storage`.
- Used by: `ofbiz-knowledge/`, domain agents, and `assistant/` for embeddings and RAG retrieval. Wired via `QDRANT_URL`, `QDRANT_API_KEY`, `QDRANT_COLLECTION`.

### 3.2 OFBiz ERP container (built from `erp@MSM`)
- Clone `lsameerdheen/erp@MSM` (§2.1) into the working directory.
- Build a Dockerfile whose `COPY` source is the cloned repo. During image build it runs `gradlew cleanAll loadAll`; the container entrypoint runs `gradlew ofbiz`.
- In the cloned repo, update `framework/entity/config/entityengine.xml` datasources `localpostgres{,olap,tenant}` → `jdbc:postgresql://${OFBIZ_DB_HOST}:${OFBIZ_DB_PORT}/<db>`, user `${POSTGRES_USER}` (password `${POSTGRES_PASSWORD}`), matching the compose service name. If committed, show diff and get approval (R3) before pushing back to `erp@MSM`; otherwise apply only in the build context.
- Expose HTTP/HTTPS ports on the compose network (e.g., `8080`, `8443`).
- Depends on `postgres` (`depends_on` + healthcheck).

### 3.3 llama decision-server container
- Image with `llama-server-cuda` (or CPU `llama-server` fallback if CUDA is not approved — R2).
- Run:
  ```bash
  llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192
  ```
  exposed on `0.0.0.0:9931`.
- GPU access via compose `deploy.resources` / `--gpus` only if approved.
- Smoke test a `choice`/`noul`/`score` request to `http://llama:9931`.

### 3.4 Application containers (built from `ofbizassitance@master`)
Clone `lsameerdheen/ofbizassitance@master` (§2.1) into the working directory. For each of `ofbiz-mcp/`, `ofbiz-knowledge/`, `agents/<domain>/`, `assistant/`, `ofbiz-agent-frontend/`, and a new `litellm-proxy/`:
- Build a Docker image from the cloned repo folder (multi-stage if a Dockerfile exists; otherwise generate one for the runtime).
- Wire env from `.env` (never inline values — R4) to compose service names:
  - `OFBIZ_MODE`, `OFBIZ_BASE_URL`, `OFBIZ_USER`, `OFBIZ_PASSWORD`
  - `REDIS_URL`, `REDIS_PASSWORD`
  - `QDRANT_URL`, `QDRANT_API_KEY`, `QDRANT_COLLECTION`
  - `LITELLM_BASE_URL`
  - `MCP_BASE_URL`, `MCP_PARTY_URL`, `MCP_COMMON_URL`, `MCP_SERVER_URL`
  - `SYSTEMONE_API_URL`, `SYSTEMONE_API_KEY`, `SYSTEMONE_MODEL`
  - `AGENT_MODEL`, `PORT`, `LOG_LEVEL`, `SKILLS_DIR`, `MEMORY_FILE`
- `OFBIZ_MODE=remote` is correct because OFBiz is a sibling container.
- Healthchecks where supported; publish host ports only for UI-facing components (frontend, LiteLLM UI).

**Compose env wiring rules (mandatory — R14):**
- Every container that reads pod-side keys declares `env_file: .env`.
- No hardcoded values in `docker-compose.yml`; use `${VAR}` interpolation from `.env`.
- Never print values during verification (R4).

**LiteLLM proxy container (with UI, per R12):**
- Service `litellm` using `ghcr.io/berriai/litellm:main-latest`.
- Mount `litellm-proxy/config.yaml` (see §4.5 for content).
- Env from `.env` (never inline — R4): `UI_USERNAME`, `UI_PASSWORD`, `LITELLM_MASTER_KEY`, `PRISMA_HEALTH_WATCHDOG_ENABLED`, `USE_PRISMA_MIGRATE`, `DISABLE_SCHEMA_UPDATE`, `PYTHONUTF8`, `NVIDIA_API_KEY`.
- Command: `--config /app/config.yaml --port 4000`.
- Expose port `4000` to the host so the UI is externally reachable at `http://localhost:4000/ui` (R12).
- `depends_on: [postgres]` if LiteLLM uses Postgres for its own DB (optional; defaults to local sqlite inside the container).
- Verify: `curl http://localhost:4000/health` → ok; open `http://localhost:4000/ui` and log in with `UI_USERNAME`/`UI_PASSWORD`.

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
1. Confirm `.env` present and required keys non-empty (§2.4) — if missing, ask user (R14).
2. Run `docker compose --env-file .env up -d --build`.
3. Run `docker compose ps` — confirm every service is `Up` / `healthy`.
4. Smoke tests:
   ```bash
   redis-cli -h redis -a "$REDIS_PASSWORD" ping   # → PONG
   curl -s "$QDRANT_URL/healthz"                 # → ok
   curl -s "$LITELLM_BASE_URL/health"            # → ok (UI at $LITELLM_BASE_URL/ui, per R12)
   ```
   Confirm `ofbiz-mcp` reaches `ofbiz`; `assistant` reaches `redis`, `qdrant`, `ofbiz`, `llama`, and `litellm`.
5. Report each service, its host port/URL (if exposed), and health status — include the LiteLLM UI URL and note credentials are in `.env` (R4).
6. Do not run `oc` commands in this path (R8).

### 3.6 Local Docker rollback
Run:
```bash
docker compose --env-file .env down -v
```
This stops and removes containers, networks, and volumes (including `pgdata`, `redisdata`, `qdrantdata`). Report what was removed and warn that Redis/Qdrant state is destroyed.

---

## 4. OPENSHIFT DEPLOYMENT PATH

Operator-shell env is used for the `oc` connection only (R15). Pod-side values flow through `openshift/secrets.yaml` (§4.0). Commands show variable names, not values (R4).

### 4.0 Connection + Secret setup (run BEFORE any deploy — R13, R15)

**Step A — verify OpenShift connection env vars (R15):**
Check `$OC_TOKEN` and `$OC_SERVER`. If either is empty, stop and ask the user:
> "OpenShift login required. Please provide:
> - `OC_TOKEN` (masked)
> - `OC_SERVER` (e.g., `https://api.<cluster>.p1.openshiftapps.com:6443`)"

Set them for this session only:
```bash
export OC_TOKEN='<user-entered-token>'
export OC_SERVER='<user-entered-server>'
```
Do not write them to `.env`, do not echo the token, and do not put them in any Secret (R15).

**Step B — log in:**
```bash
oc login --token="$OC_TOKEN" --server="$OC_SERVER"
```

**Step C — resolve / confirm namespace:**
```bash
export OC_NAMESPACE="${OC_NAMESPACE:-${OC_PROJECT:-ofbiz-assistant}}"
oc project "$OC_NAMESPACE" || oc new-project "$OC_NAMESPACE"
```
Derive `OC_APPS_DOMAIN` from `OC_SERVER` (strip `api.` prefix, keep the cluster domain + `apps` subdomain), and set `OC_IMAGE_REGISTRY=image-registry.openshift-image-registry.svc:5000` if unset.

**Step D — apply the secrets file (idempotent — R5):**
Pod-side values come from the user's `.env` (if present) or a prompt; they are written into `openshift/secrets.yaml` (git-ignored with real values), then applied:
```bash
oc get secret -n "$OC_NAMESPACE" -l app.kubernetes.io/part-of=ofbiz-assistant
# If any of the 6 secrets is missing:
oc apply -f openshift/secrets.yaml -n "$OC_NAMESPACE"
```

**Secret map (source of truth — `openshift/secrets.yaml`):**

| Secret | Pod-side keys | Consumed by |
| :--- | :--- | :--- |
| `ofbiz-db-secret` | `POSTGRES_USER`, `POSTGRES_PASSWORD` | `postgres`, `ofbiz` |
| `ofbiz-app-secret` | `OFBIZ_USER`, `OFBIZ_PASSWORD` | `ofbiz-mcp`, `assistant`, `domain-agents` |
| `redis-secret` | `REDIS_PASSWORD` | `redis`, `assistant`, `ofbiz-mcp`, `domain-agents` |
| `qdrant-secret` | `QDRANT_API_KEY` | `qdrant`, `ofbiz-knowledge`, `assistant` |
| `systemone-secret` | `SYSTEMONE_API_KEY` | `assistant`, `domain-agents` |
| `litellm-secret` | `UI_USERNAME`, `UI_PASSWORD`, `LITELLM_MASTER_KEY`, `NVIDIA_API_KEY`, `PRISMA_HEALTH_WATCHDOG_ENABLED`, `USE_PRISMA_MIGRATE`, `DISABLE_SCHEMA_UPDATE`, `PYTHONUTF8` | `litellm` |

**Verify keys present (names only — R4):**
```bash
for s in ofbiz-db-secret ofbiz-app-secret redis-secret qdrant-secret systemone-secret litellm-secret; do
  echo "== $s =="
  oc get secret "$s" -n "$OC_NAMESPACE" -o jsonpath='{.data}' | tr ',' '\n' | cut -d: -f1
done
```
If any placeholder (`REPLACE_ME`, `CHANGE`, `TBD`) remains → stop (R2/R4).

**Non-secret config:** URLs, modes, and collection names are carried either via inline `env:` in each Deployment using values from pod-side config, or via a ConfigMap named `ofbiz-config` (`openshift/configmap.yaml`).

**Example Deployment fragment (pattern for every component):**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ofbiz-mcp
spec:
  template:
    spec:
      containers:
        - name: ofbiz-mcp
          image: image-registry.openshift-image-registry.svc:5000/${OC_NAMESPACE}/ofbiz-mcp:latest
          env:
            - name: OFBIZ_MODE
              value: remote
            - name: OFBIZ_BASE_URL
              value: https://ofbiz-${OC_NAMESPACE}.${OC_APPS_DOMAIN}
            - name: OFBIZ_USER
              valueFrom: { secretKeyRef: { name: ofbiz-app-secret, key: OFBIZ_USER } }
            - name: OFBIZ_PASSWORD
              valueFrom: { secretKeyRef: { name: ofbiz-app-secret, key: OFBIZ_PASSWORD } }
            - name: REDIS_PASSWORD
              valueFrom: { secretKeyRef: { name: redis-secret, key: REDIS_PASSWORD } }
            - name: REDIS_URL
              value: "redis://:$(REDIS_PASSWORD)@redis:6379/0"
```

Rules visible in the example:
- Sensitive env vars must come from `secretKeyRef` (R4, R13).
- Non-secret env vars are inline or from a ConfigMap.
- `OC_NAMESPACE` and `OC_APPS_DOMAIN` are used by the operator to build URLs/image paths — not injected as pod env.
- `OC_TOKEN` / `OC_SERVER` never appear in a Deployment spec (R15).
- For convenience, `envFrom: [{ secretRef: { name: <secret> } }]` may be used when a pod consumes all keys of a secret — but for components that only need one or two keys (e.g., `redis-secret` for `assistant`), prefer explicit `secretKeyRef` for clarity.

### 4.1 Deployment 1 — Infrastructure + OFBiz ERP server
- `oc login --token="$OC_TOKEN" --server="$OC_SERVER"` (R15 already satisfied).
- **PostgreSQL** — Deployment + Service + Route + PVC; env from `ofbiz-db-secret`; create DBs from pod-side DB-name keys.
- **Redis** — Deployment + Service + PVC; `--requirepass` from `redis-secret/REDIS_PASSWORD`.
- **Qdrant** — Deployment + Service + PVC; `QDRANT__SERVICE__API_KEY` from `qdrant-secret/QDRANT_API_KEY`.
- **OFBiz ERP** (from `erp@MSM`) — clone, edit `framework/entity/config/entityengine.xml` to point at the postgres service (`ofbiz-db-secret`), build image, init `gradlew cleanAll loadAll`, run; env from `ofbiz-app-secret`; record the OFBiz route.

### 4.2 Deployment 1 verification — pod state
- `oc login --token="$OC_TOKEN" --server="$OC_SERVER"`.
- For `postgres`, `redis`, `qdrant`, `ofbiz`, `systemone`: confirm exactly 1 pod is running (scale up if 0, scale down if >1).
- Verify OFBiz responds on its route; Redis answers `PING`; Qdrant `/healthz` returns `ok`.

### 4.3 Deployment 2 — llama decision-model server
- `oc login --token="$OC_TOKEN" --server="$OC_SERVER"`.
- Install `llama-serve` for CUDA (R2 approval required). Start:
  ```bash
  llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192
  ```
  exposed on `0.0.0.0:9931`.
- Smoke test with a `choice`/`noul`/`score` request and confirm the response.

### 4.4 Deployment 3 — OFBiz Assistant components (from `ofbizassitance@master`)

#### 4.4.1 Discovery (do NOT deploy yet)
- Clone `lsameerdheen/ofbizassitance@master` (§2.1).
- List existing resources in the namespace.
- Map top-level folders in the clone and report presence of: `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/`.
- Report discovered agent domains.

#### 4.4.2 Domain agents *(requires `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`)*
- For each `agents/<domain>/`: build a separate Docker image (multi-stage if Dockerfile exists; otherwise generate one), push to the OpenShift internal registry, deploy Deployment + Service, add health/readiness probes.
- Env: `OFBIZ_USER`/`OFBIZ_PASSWORD` ← `ofbiz-app-secret`; `REDIS_URL` referencing `redis-secret/REDIS_PASSWORD`; `QDRANT_URL` + `QDRANT_API_KEY` ← `qdrant-secret`; `SYSTEMONE_API_URL` + `SYSTEMONE_API_KEY` ← `systemone-secret`.
- Report Deployments/Services/Routes.

#### 4.4.3 `ofbiz-mcp` server *(requires `ofbiz-app-secret`, `redis-secret`)*
- In the cloned `ofbiz-mcp/`, modify config to read from env vars: `OFBIZ_MODE=local|remote`; when remote: `OFBIZ_BASE_URL`, `OFBIZ_USER`, `OFBIZ_PASSWORD`; `REDIS_URL` for context/session caching. Fail fast if remote and `OFBIZ_BASE_URL` is missing.
- Containerize and deploy with `OFBIZ_MODE=remote`, `OFBIZ_BASE_URL` pointing to the OFBiz route from §4.1, and `REDIS_URL` pointing to the Redis service.
- Commit & push using `$GITHUB_PAT` only after R3 approval.
- Report the MCP route and confirm it reaches remote OFBiz and Redis.

#### 4.4.4 `ofbiz-knowledge` MCP server *(requires `qdrant-secret`)*
- Confirm `ofbiz-knowledge/` exists in the clone, containerize, deploy Deployment + Service + Route, wire env vars to OFBiz, MCP server, and `QDRANT_URL`/`QDRANT_API_KEY` (vector store for embeddings/RAG).
- Report the Knowledge MCP route and confirm it reaches Qdrant.

#### 4.4.5 `assistant` module *(requires `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`)*
- Containerize `assistant/` from the clone.
- Deploy with `OFBIZ_MODE=remote`, `OFBIZ_BASE_URL` pointing to the OFBiz route, `REDIS_URL` (context management), `QDRANT_URL`/`QDRANT_API_KEY` (vector retrieval), `SYSTEMONE_API_KEY` ← `systemone-secret`.
- Commit & push using `$GITHUB_PAT` only after R3 approval.
- Verify the assistant endpoint responds and reaches OFBiz, Redis, and Qdrant.

#### 4.4.6 `ofbiz-agent-frontend`
- Containerize `ofbiz-agent-frontend/` as a Node.js image.
- Create BuildConfig + Deployment + Service + Route.
- Wire env vars to: domain agents, MCP server, Knowledge MCP server, and LiteLLM proxy (see §4.5).
- Report the frontend external Route URL (using `${OC_APPS_DOMAIN}`).

### 4.5 LiteLLM proxy (for "super" agent models, with UI enabled per R12) *(requires `litellm-secret`)*
- In the `ofbizassitance` clone, create `litellm-proxy/` with `Dockerfile` + `config.yaml`:
  ```yaml
  model_list:
    - model_name: lms-nvidia-nims
      litellm_params:
        model: openai/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning
        api_base: https://integrate.api.nvidia.com/v1
        api_key: os.environ/NVIDIA_API_KEY   # R4: no plaintext
        timeout: 3600
  ```
- `litellm-secret` already exists from §4.0 — do not recreate inline (R13). Verify with `oc get secret litellm-secret -n "$OC_NAMESPACE"`.
- Build image, push to `$OC_IMAGE_REGISTRY/$OC_NAMESPACE/litellm`.
- Deployment `env:` — every key from `litellm-secret` via `secretKeyRef`:
  - `UI_USERNAME` ← `litellm-secret/UI_USERNAME`
  - `UI_PASSWORD` ← `litellm-secret/UI_PASSWORD`
  - `LITELLM_MASTER_KEY` ← `litellm-secret/LITELLM_MASTER_KEY`
  - `NVIDIA_API_KEY` ← `litellm-secret/NVIDIA_API_KEY`
  - `PRISMA_HEALTH_WATCHDOG_ENABLED` ← `litellm-secret/PRISMA_HEALTH_WATCHDOG_ENABLED`
  - `USE_PRISMA_MIGRATE` ← `litellm-secret/USE_PRISMA_MIGRATE`
  - `DISABLE_SCHEMA_UPDATE` ← `litellm-secret/DISABLE_SCHEMA_UPDATE`
  - `PYTHONUTF8` ← `litellm-secret/PYTHONUTF8`
- Route to port `4000`; UI URL `https://<route>-${OC_NAMESPACE}.${OC_APPS_DOMAIN}/ui` (R12). Report URL (not credentials — R4).
- Verify: `curl https://<litellm-route>/health` → ok; UI login; smoke call to `lms-nvidia-nims`.

### 4.6 Final commit (only after R3 approval)
- Stage Dockerfiles, K8s/OpenShift manifests, `openshift/secrets.yaml.template` (placeholders only), `openshift/configmap.yaml`, compose files, and code changes (`ofbiz-mcp` remote config, `litellm-proxy` files).
- Never stage `openshift/secrets.yaml` or `.env` with real values (R4/R13) — ensure `.gitignore` covers them.
- Show diff and proposed commit message; obtain approval.
- Commit & push to `ofbizassitance@master` (and `erp@MSM` if `entityengine.xml` changed) using `$GITHUB_PAT`.
- Report commit SHA and changed files.

### 4.7 OpenShift teardown / rollback (run only on request)
- `oc delete` resources created in §4.0–4.6 by name, including all 6 Secrets (`ofbiz-db-secret`, `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`, `litellm-secret`) and Redis/Qdrant PVCs — warn that PVC deletion destroys state.
- Confirm namespace is clean of this deployment's resources.

---

## 5. REPORTING FORMAT

For every task, report:
- **(a)** Platform used (Local Docker or OpenShift)
- **(b)** Config source — Local Docker: `.env` loaded / prompted; OpenShift: connection source (env or prompted)
- **(c)** Repos cloned (name / branch / commit SHA)
- **(d)** Prerequisites missing + approval status
- **(e)** Resources created (container/service/pod/PVC, name/kind/route/port)
- **(f)** Smoke tests including Redis `PING`, Qdrant `/healthz`, LiteLLM `/health`
- **(g)** LiteLLM UI URL (credentials by reference only — R4)
- **(h)** Secrets applied (§4.0, names only)
- **(i)** Commit SHA if any
- **(j)** Rollback command

---

## Instructions

1. **Ask platform (R1)** — Local Docker or OpenShift (or other approved cloud). Default to Local Docker if cloud not approved.
2. **Config load:**
   - **Local Docker:** check `.env` in the working directory. If present and all pod-side keys are non-empty → use it. If missing or keys empty → ask the user for the missing values, write `.env` (git-ignored), then proceed (R14). Skip all OC login steps.
   - **OpenShift / cloud:** verify `$OC_TOKEN` and `$OC_SERVER` are set in the shell. If either is missing → stop and ask the user to enter them (R15). Do not read them from `.env`; do not echo the token. Then `oc login --token="$OC_TOKEN" --server="$OC_SERVER"`. Pod-side values are collected from the user's `.env` (if present) or prompted, then written into `openshift/secrets.yaml` and applied (R13).
3. **Clone the required repos from GitHub (§2.1)** — never read source from a local path (R10).
4. **Prerequisites check (§2.2).** If anything is missing, stop and ask for approval (R2).
5. **OpenShift only:** apply `openshift/secrets.yaml` (§4.0).
6. **Deploy in dependency order:** infrastructure first (`postgres`, `redis`, `qdrant`), then OFBiz ERP, then llama decision server, then application components.
7. **Local Docker:** run only `docker`, `docker compose`, and `git` on the host (R9).
8. **Persistence:** named volumes for Redis/Qdrant locally, PVCs on OpenShift (R11).
9. **LiteLLM:** env vars from `.env` / `litellm-secret`; externally expose the UI (R12).
10. **Approval gates:** pause at installs (R2) and `git commit`/`push` (R3).
11. **Verify every component** with its smoke test (R6), including Redis `PING`, Qdrant `/healthz`, LiteLLM `/health` + UI reachability.
12. **Report** using the §5 format.

### Guardrails (do not skip)
- Never deploy before `.env` (Local) or the connection env vars (OpenShift) are loaded and verified (R14, R15).
- Never read, copy, or build source from a local host path (R10).
- Never auto-install dependencies (R2).
- Never commit or push without explicit approval (R3).
- Never hardcode secrets (R4) — including `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD`, `NVIDIA_API_KEY`, `POSTGRES_PASSWORD`, `OFBIZ_PASSWORD`, `OFBIZ_API_KEY`.
- Never print secret values — names/keys only (R4).
- Never create ad-hoc OpenShift secrets — always use `openshift/secrets.yaml` (§4.0, R13).
- Never commit `openshift/secrets.yaml` or `.env` with real values — only the `.template` (R4/R13).
- Never put `OC_TOKEN` or `OC_SERVER` into `.env`, a k8s Secret, or a pod spec — they are operator-shell only (R15).
- Never deploy Redis or Qdrant with ephemeral storage (R11).
- Never deploy LiteLLM without UI enabled and externally exposed (R12).
- Never create duplicate resources — check first (R5).
- Never run `oc` when Local Docker is selected, and vice versa (R8).
- Never run host-side `gradlew`/`java`/`node` in Local Docker (R9).

### On failure
1. Stop at the failing step.
2. Report the failing step and every resource created so far (R7).
3. Offer the rollback command from §3.6 or §4.7.

---

## Examples

### Example 1 — Local Docker, `.env` present (R14)
> **User:** "Use Local Docker. Deploy the OFBiz ERP."
> **Assistant:** "I found `.env` in the working directory and all required pod-side keys are present. I'll build and start with `docker compose --env-file .env up -d --build`. No OC login needed for Local Docker. Proceeding?"

### Example 2 — Local Docker, `.env` missing (R14 prompts)
> **User:** "Use Local Docker. Deploy the OFBiz Assistant."
> **Assistant:** "`.env` is missing. Please provide the pod-side values — `POSTGRES_PASSWORD`, `OFBIZ_USER`, `OFBIZ_PASSWORD`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD`, `NVIDIA_API_KEY`, … (paste them, or drop an `.env` file here)."

### Example 3 — OpenShift, `$OC_TOKEN`/`$OC_SERVER` already set (R15)
> **User:** "Use OpenShift. Deploy the OFBiz Assistant."
> **Assistant:** "`$OC_TOKEN` and `$OC_SERVER` are set in your shell. I'll run `oc login --token="$OC_TOKEN" --server="$OC_SERVER"`, confirm the namespace, apply `openshift/secrets.yaml`, then deploy."

### Example 4 — OpenShift, `$OC_TOKEN`/`$OC_SERVER` missing (R15 prompts)
> **User:** "Use OpenShift. Deploy the OFBiz Assistant."
> **Assistant:** "`$OC_TOKEN` / `$OC_SERVER` are not set in the shell. Please enter them (token masked):
> - `OC_TOKEN`: `********`
> - `OC_SERVER`: `https://api.<cluster>.p1.openshiftapps.com:6443`
> I'll use them for `oc login` only — they will not be written to `.env` or any Secret."

### Example 5 — Apply OpenShift secrets (R13)
> **User:** "Set up the OpenShift secrets."
> **Assistant:** "I'll verify `openshift/secrets.yaml` exists, then run `oc apply -f openshift/secrets.yaml -n $OC_NAMESPACE`. I'll confirm all six secrets exist and no placeholders remain (names only — no values printed). Proceeding?"

### Example 6 — Local compose env wiring (R14)
`env_file: .env` + `${VAR}` interpolation; no hardcoded values in `docker-compose.yml`.

### Example 7 — Clone from GitHub, not local path (R10)
> **User:** "Use Local Docker. Deploy the OFBiz ERP."
> **Assistant:** "I'll clone `erp@MSM` into `deploy/local/erp/` and build from the clone. No local source path used. The image builds with `gradlew cleanAll loadAll` and runs `gradlew ofbiz`. Approve?"

### Example 8 — Approval gate on install (R2)
> **User:** "Use OpenShift. Deploy the llama decision server."
> **Assistant:** "I need to install `llama-serve` with CUDA. Approve the install?"

### Example 9 — Approval gate on git (R3)
> **User:** "Commit the `ofbiz-mcp` changes."
> **Assistant:** *[shows diff]* "Approve commit to `ofbizassitance@master`?"

### Example 10 — Verification & reporting (R6 / §5)
> **User:** "Restart the local containers."
> **Assistant:** "Local Docker (`.env` loaded): `postgres` up, `redis` up (`PING`→`PONG`), `qdrant` up (`/healthz`→`ok`), `ofbiz` up, `llama` up, `litellm` up (`/health`→`ok`, UI at `http://localhost:4000/ui`), `systemone` restarting→healthy. Rollback: `docker compose --env-file .env down -v`."

### Example 11 — LiteLLM UI (R12)
Port `4000` exposed; UI at `/ui`; credentials from `litellm-secret` (OpenShift) or `.env` (Local Docker).

### Example 12 — Rollback (R7 / §3.6 or §4.7)
- **Local:** `docker compose --env-file .env down -v`.
- **OpenShift:** `oc delete ...` including all 6 Secrets + PVCs; warn that PVC deletion destroys state.

---

## Summary of changes applied (v1.4.0 → v1.8.0)

| Area | Change |
| :--- | :--- |
| **Version** | `1.4.0` → `1.8.0` |
| **Description** | Adds "OpenShift/cloud connection values (`$OC_TOKEN`/`$OC_SERVER`) come from the environment or a user prompt — never from `.env`." |
| **Metadata — removed** | `OC_TOKEN`, `OC_SERVER` removed from `secret-env-vars` (now operator-only). |
| **Metadata — added** | `env-file` block (`.env` path, `used-by: [local-docker]`, `openshift-shell-env`, `pod-side-keys`); `openshift-secrets-file` block with **6** resources including `systemone-secret`; new triggers (`openshift secrets`, `oc login`, `load dotenv`); new example "Apply the OpenShift secrets". |
| **Visible table** | New **Env file** row (`.env`), **OpenShift shell env** row (`$OC_TOKEN`, `$OC_SERVER`), **OpenShift secrets file** row; secret env vars list updated (`OC_TOKEN`/`OC_SERVER` removed, added `GITHUB_PAT`, `POSTGRES_PASSWORD`, `OFBIZ_API_KEY`). |
| **R13** (new) | `openshift/secrets.yaml` is the single source of in-cluster secrets. |
| **R14** (new) | `.env` first (Local Docker only); prompt user if missing; `.env` not read by `oc`. |
| **R15** (new) | OC connection from env or user prompt (OpenShift/cloud only); never in `.env`; never in Secrets/pods. |
| **R4 / R12 refined** | References `litellm-secret` (§4.0) and `.env`; never print values. |
| **§2.2** | Platform-specific prerequisites updated — Local requires `.env` or prompt (no OC); OpenShift requires `$OC_TOKEN`/`$OC_SERVER` (env or prompt). |
| **§2.3** (new) | Configuration flow per platform — `.env` for Local Docker; shell env + Secret for OpenShift; explicit prompt wording for missing OC values. |
| **§2.4** (new) | Pod-side keys list + verification commands (names only). |
| **§3.1** | Infra container env now references `.env` variables by name (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `OFBIZ_DB_PORT`, `REDIS_PORT`, `QDRANT_PORT`). |
| **§3.4** | Added **Compose env wiring rules** and a full `docker-compose.yml` snippet (`env_file: .env` + `${VAR}`). |
| **§3.5** | Step 1: confirm `.env` loaded; smoke tests use `$REDIS_PASSWORD`, `$QDRANT_URL`, `$LITELLM_BASE_URL`. |
| **§3.6** | `docker compose --env-file .env down -v`. |
| **§4 intro** | Notes operator-shell env is for the `oc` connection only; pod-side values via `secrets.yaml`. |
| **§4.0** (new) | Connection + Secret setup — steps A–D: verify/prompt `$OC_TOKEN`/`$OC_SERVER`, `oc login`, resolve `OC_NAMESPACE`/`OC_APPS_DOMAIN`/`OC_IMAGE_REGISTRY`, apply `openshift/secrets.yaml`; **secret map** table (6 secrets); verify commands (names only); **example Deployment fragment** showing `secretKeyRef`; note that `OC_TOKEN`/`OC_SERVER` never appear in pod spec. |
| **§4.1.1–4.1.4** | Each references its specific secret names; OFBiz ERP uses `ofbiz-db-secret` + `ofbiz-app-secret`. |
| **§4.4.2–4.4.5** | Each task references the specific secrets it consumes (added `systemone-secret` for domain agents and assistant). |
| **§4.5** | Step 2 now **verifies** `litellm-secret` from §4.0 (no inline creation); step 4 lists all 8 `secretKeyRef` mappings. |
| **§4.6** | Explicitly excludes `openshift/secrets.yaml` and `.env` from staging; only `.template` is committed. |
| **§4.7** | Includes deleting all 6 Secrets + PVCs. |
| **§5** (new) | Reporting format — (a)–(j), including config source, secrets applied (names only), LiteLLM UI URL. |
| **`## Instructions`** (new) | 12-step workflow + guardrails + on-failure behaviour. |
| **`## Examples`** (new) | 12 numbered examples covering Local (with/without `.env`), OpenShift (env set/prompted), secrets apply, compose wiring, clone from GitHub, approval gates, verification, LiteLLM UI, rollback. |