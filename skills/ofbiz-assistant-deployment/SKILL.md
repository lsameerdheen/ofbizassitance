---
name: ofbiz-assistant-deployment
description: >
  Deployment engineering skill for the OFBiz Assistant platform. Use when the
  user asks to deploy, verify, restart, containerize, or roll back any OFBiz
  Assistant component (OFBiz ERP, PostgreSQL, llama decision server,
  ofbiz-mcp, ofbiz-knowledge, domain agents, assistant, ofbiz-agent-frontend,
  LiteLLM proxy) to a Local Docker environment or OpenShift. All source code
  is cloned from GitHub repositories — never from local host paths. Enforces
  platform choice, approval gates for installs and git, secret hygiene,
  idempotency, and per-task verification.
license: MIT
version: 1.2.0
metadata:
  author: ameerdeen@gmail.com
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
    - llama-decision-server
    - ofbiz-mcp
    - ofbiz-knowledge
    - domain-agents
    - assistant
    - ofbiz-agent-frontend
    - litellm-proxy
  required-tools: [docker, docker-compose, oc, git]
  optional-tools: [cuda, nvidia-container-toolkit, podman]
  host-run-tools: []   # No host Java/Node/gradlew; all build/run inside containers
  secret-env-vars:
    - OC_TOKEN
    - OC_SERVER
    - GITHUB_PAT
    - NVIDIA_API_KEY
    - OFBIZ_DB_PASSWORD
    - OFBIZ_PASSWORD
    - LITELLM_MASTER_KEY
  triggers:
    - deploy ofbiz
    - deploy ofbiz assistant
    - local docker deployment
    - docker compose deployment
    - openshift deployment
    - restart containers
    - restart pods
    - scale pods
    - containerize agent
    - deploy litellm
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
    - "Restart the local Docker containers for postgres, ofbiz, and systemone"
    - "Containerize the ofbiz-mcp server and deploy to OpenShift"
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
|---|---|
| **Name** | `ofbiz-assistant-deployment` |
| **Version** | 1.2.0 |
| **Author** | ameersoftware |
| **Owner** | lsameerdheen |
| **License** | MIT |
| **Platforms** | Local Docker, OpenShift |
| **Tags** | deployment, docker, openshift, ofbiz, containerization |
| **Components** | ofbiz-erp, postgres, llama-decision-server, ofbiz-mcp, ofbiz-knowledge, domain-agents, assistant, ofbiz-agent-frontend, litellm-proxy |
| **Required tools** | `docker`, `docker-compose`, `oc`, `git` |
| **Optional tools** | `cuda`, `nvidia-container-toolkit`, `podman` |
| **Host-run tools** | none — Java/Node/gradlew run **inside containers only** |
| **Secret env vars** | `OC_TOKEN`, `OC_SERVER`, `GITHUB_PAT`, `NVIDIA_API_KEY`, `OFBIZ_DB_PASSWORD`, `OFBIZ_PASSWORD`, `LITELLM_MASTER_KEY` |
| **Approval gates** | install dependencies, git commit/push |
| **Sections** | `## Instructions`, `## Examples` |
| **Allowed tools** | Read, Write, Edit, Bash, Glob, Grep |
| **Source repo (ERP)** | `github.com/lsameerdheen/erp` @ `MSM` |
| **Source repo (Assistant)** | `github.com/lsameerdheen/ofbizassitance` @ `master` |

## 1. RULES (apply to every task)

- **R1 – Platform:** Before starting, ask the user to choose the deployment
  platform: **Local Docker** or **OpenShift**. If the chosen cloud platform
  is not approved, default to **Local Docker**.
- **R2 – Approval gate (install / destructive):** Execute only
  environment-related deployment activities. If any dependency (software,
  library, CLI, CUDA, etc.) is missing, **stop and ask for approval** before
  installing. Never auto-install.
- **R3 – Approval gate (git):** Do **not** `git commit` or `git push` until
  the user explicitly approves. Show the diff and proposed commit message
  first.
- **R4 – Secrets:** Never write tokens, PATs, API keys, or DB passwords in
  plaintext into prompts, manifests, or code. Reference them from
  environment variables, OpenShift `Secret`s, or `.env` files that are
  git-ignored.
- **R5 – Idempotency:** Before creating a resource (container, compose
  service, build, deployment, service, route, secret), check if it already
  exists. If it exists, reuse or patch it — do not create duplicates.
- **R6 – Verification:** Every deployment task ends with a health check /
  smoke test and a report of the endpoint/URL.
- **R7 – Rollback:** Record the resource names created. If a task fails,
  report the failing step and the resources created so they can be rolled
  back.
- **R8 – Scope:** Local Docker and OpenShift paths are separate. Do not run
  `oc` commands when Local Docker is selected, and do not run
  `docker compose` when OpenShift is selected.
- **R9 – No host-side runtime:** In the Local Docker path, do **not** run
  `gradlew`, `java`, `node`, or `npm` on the host. All builds and runtimes
  happen inside containers. Host only runs `docker`, `docker compose`, and
  `git`.
- **R10 – GitHub-only source:** All source code — OFBiz framework and all
  assistant components — is cloned from the GitHub repositories listed in
  §2. **Never** read, copy, build, or run source from a local host directory
  (e.g., `D:\...`). Working directories hold only cloned repos, generated
  Dockerfiles, compose files, manifests, and build outputs.

## 2. SOURCE REPOSITORIES & PREREQUISITES

### 2.1 Source repositories (clone these; do not use local paths)

| Repo | URL | Branch | Contents |
|---|---|---|---|
| **erp** | `github.com/lsameerdheen/erp` | `MSM` | OFBiz framework (`framework/`, `applications/`, `gradlew`, etc.) |
| **ofbizassitance** | `github.com/lsameerdheen/ofbizassitance` | `master` | `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/` |

Clone with `$GITHUB_PAT` over HTTPS (R4) into a fresh working directory, e.g.:

    git clone -b MSM    https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/erp.git
    git clone -b master https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/ofbizassitance.git

Always `git pull --ff-only` before building so the deployment uses the latest
committed source.

### 2.2 Prerequisites check (run first)

**Common:** `git` available; both repos accessible with `$GITHUB_PAT`.

**If Local Docker:**
- `docker` engine running; `docker compose` (v2) available.
- `nvidia-container-toolkit` + GPU only if the llama container will use CUDA
  (otherwise CPU fallback).
- No host Java/Node/gradlew required.

**If OpenShift:**
- `oc` CLI available; `docker` available for building images.
- CUDA node / GPU support only if OpenShift llama task is selected.

If any required tool is missing → apply R2. Confirm the OpenShift
project/namespace and list existing resources (`oc get all`) before any
change. Apply R5.

## 3. LOCAL DOCKER DEPLOYMENT PATH
*(used when Local Docker is selected, or cloud is not approved)*

All components run as containers on a single Docker network. Create a
dedicated working folder (e.g., `deploy/local/`) holding cloned repos,
Dockerfiles, `docker-compose.yml`, and a git-ignored `.env` for secrets.
Source comes from the GitHub repos in §2.1 (R10) — never from local paths.

### 3.1 PostgreSQL container
- Service `postgres` from official `postgres` image.
- Env: `POSTGRES_USER=ofbiz`, `POSTGRES_PASSWORD=$OFBIZ_DB_PASSWORD`.
- Init script creates DBs `ofbiz`, `ofbizolap`, `ofbiztenant`
  (UTF8, template0) and grants ALL to `ofbiz`.
- Internal DNS name: `postgres:5432`.

### 3.2 OFBiz ERP container (built from `erp@MSM`)
- Clone `lsameerdheen/erp@MSM` (§2.1) into the working directory.
- Build a Dockerfile whose `COPY` source is the cloned repo. During image
  build it runs `gradlew cleanAll loadAll`; the container entrypoint runs
  `gradlew ofbiz`.
- In the cloned repo, update `framework/entity/config/entityengine.xml`
  datasources `localpostgres{,olap,tenant}` →
  `jdbc:postgresql://postgres:5432/<db>`, user `ofbiz` (password from
  `$OFBIZ_DB_PASSWORD`), matching the compose service name.
  If this change is committed, show the diff and get approval (R3) before
  pushing back to `erp@MSM`; otherwise apply it only inside the build context.
- Expose HTTP/HTTPS ports on the compose network (e.g., `8080`, `8443`).
- Depends on `postgres` (compose `depends_on` + healthcheck).

### 3.3 llama decision-server container
- Image with `llama-server-cuda` (or CPU `llama-server` fallback if CUDA is
  not approved — R2).
- Run:
  `llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192`
  exposed on `0.0.0.0:9931`.
- GPU access via compose `deploy.resources` / `--gpus` only if approved.
- Smoke test a `choice`/`noul`/`score` request to `http://llama:9931`.

### 3.4 Application containers (built from `ofbizassitance@master`)
Clone `lsameerdheen/ofbizassitance@master` (§2.1) into the working directory.
For each of `ofbiz-mcp/`, `ofbiz-knowledge/`, `agents/<domain>/`,
`assistant/`, `ofbiz-agent-frontend/`, and a new `litellm-proxy/`:
- Build a Docker image from the cloned repo folder (multi-stage if a
  Dockerfile exists; otherwise generate one for the runtime).
- Wire env vars to **compose service names**, e.g.:
  - `OFBIZ_MODE=remote`
  - `OFBIZ_BASE_URL=http://ofbiz:8080`
  - `OFBIZ_USER` / `OFBIZ_PASSWORD` from `.env`
  - MCP / Knowledge / agents / assistant / frontend / LiteLLM base URLs
    as `http://<service>:<port>`
- Note: from inside a container, OFBiz is reached "remotely" over the Docker
  network, so `OFBIZ_MODE=remote` is correct.
- Add healthchecks where supported; expose ports on the host only for
  components the user needs to access (e.g., frontend).

### 3.5 Start, verify, report
1. `docker compose up -d --build` (or `docker compose build` then `up -d`).
2. `docker compose ps` — every service `Up` / `healthy`.
3. Run each component's smoke test (as defined in its task); confirm
   container-to-container connectivity (e.g., `ofbiz-mcp` reaches `ofbiz`).
4. Report each service, its host port/URL (if exposed), and health status.
5. **Do not run `oc` commands** in this path (R8).

### 3.6 Local Docker rollback
- `docker compose down -v` to stop and remove containers, networks, and
  volumes for this deployment. Report what was removed.

## 4. OPENSHIFT DEPLOYMENT PATH

> All tokens/PATs/API keys below must be supplied by the operator via
> environment variables (e.g., `$OC_TOKEN`, `$GITHUB_PAT`, `$NVIDIA_API_KEY`)
> per R4. Commands show the variable name, not the value.

### 4.1 Deployment 1 — OFBiz ERP server (from `erp@MSM`)
1. `oc login --token=$OC_TOKEN --server=$OC_SERVER`.
2. Deploy PostgreSQL with external access. Create role `ofbiz/ofbiz`
   (password from `$OFBIZ_DB_PASSWORD`) and DBs `ofbiz`, `ofbizolap`,
   `ofbiztenant` (UTF8, template0); grant ALL.
3. Clone `lsameerdheen/erp@MSM` (§2.1). In the clone, update
   `framework/entity/config/entityengine.xml` datasources
   `localpostgres{,olap,tenant}` → `jdbc:postgresql://<host>/<db>`, user
   `ofbiz`. If this change is committed, show the diff and get approval (R3)
   before pushing back to `erp@MSM`; otherwise apply it only inside the build
   context.
4. Build the OFBiz container image from the cloned repo (or from the repo
   branch in OpenShift). Init with `gradlew cleanAll loadAll` inside the
   build/deploy job.
5. Run the OFBiz container.
6. Verify the OFBiz endpoint and **record its external route** for later
   tasks.

### 4.2 Deployment 1 verification — pod state
1. `oc login --token=$OC_TOKEN --server=$OC_SERVER`.
2. For each of `postgres`, `ofbiz`, `systemone`: confirm exactly 1 pod is
   running (scale up if 0, scale down if >1).
3. Verify OFBiz responds on its route.

### 4.3 Deployment 2 — llama decision-model server
1. `oc login --token=$OC_TOKEN --server=$OC_SERVER`.
2. Install `llama-serve` for CUDA (R2 approval required). Start:
   `llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192`, exposed on
   `0.0.0.0:9931`.
3. Smoke test with a `choice`/`noul`/`score` request and confirm the
   response.

### 4.4 Deployment 3 — OFBiz Assistant components (from `ofbizassitance@master`)

**4.4.1 Discovery (do NOT deploy yet)**
- Clone `lsameerdheen/ofbizassitance@master` (§2.1).
- List existing resources in the namespace.
- Map top-level folders in the clone and report presence of:
  `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`,
  `ofbiz-knowledge/`, `assistant/`.
- Report discovered agent domains.

**4.4.2 Domain agents**
- For each `agents/<domain>/`: build a separate Docker image (multi-stage
  if Dockerfile exists; otherwise generate one), push to the OpenShift
  internal registry, deploy Deployment + Service, add health/readiness
  probes, report Deployments/Services/Routes.

**4.4.3 ofbiz-mcp server**
- In the cloned `ofbiz-mcp/`, modify config to read from env vars:
  `OFBIZ_MODE=local|remote`; when `remote`: `OFBIZ_BASE_URL`,
  `OFBIZ_USER`, `OFBIZ_PASSWORD`; when `local`: existing localhost
  defaults. Fail fast if `remote` and `OFBIZ_BASE_URL` is missing.
- Containerize and deploy with `OFBIZ_MODE=remote` and `OFBIZ_BASE_URL`
  pointing to the OFBiz route from 4.1.
- Commit & push using `$GITHUB_PAT` **only after R3 approval**.
- Report the MCP route and confirm it reaches remote OFBiz.

**4.4.4 ofbiz-knowledge MCP server**
- Confirm `ofbiz-knowledge/` exists in the clone, containerize, deploy
  Deployment + Service + Route, wire env vars to OFBiz and MCP server.
- Report the Knowledge MCP route.

**4.4.5 assistant module**
- Containerize `assistant/` from the clone.
- Deploy with `OFBIZ_MODE=remote` and `OFBIZ_BASE_URL` pointing to the
  OFBiz route.
- Commit & push using `$GITHUB_PAT` **only after R3 approval**.
- Verify the assistant endpoint responds and reaches remote OFBiz.

**4.4.6 ofbiz-agent-frontend**
- Containerize `ofbiz-agent-frontend/` as a Node.js image.
- Create BuildConfig + Deployment + Service + Route.
- Wire env vars to: domain agents, MCP server, Knowledge MCP server, and
  LiteLLM proxy (see 4.5).
- Report the frontend external Route URL.

### 4.5 LiteLLM proxy (for "super" agent models)
1. In the `ofbizassitance` clone, create `litellm-proxy/` with Dockerfile +
   `config.yaml`:

   ```yaml
   model_list:
     - model_name: lms-nvidia-nims
       litellm_params:
         model: openai/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning
         api_base: https://integrate.api.nvidia.com/v1
         api_key: os.environ/NVIDIA_API_KEY   # R4: no plaintext
         timeout: 3600