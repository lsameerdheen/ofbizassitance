---
name: ofbiz-assistant-openshift
description: >
  OpenShift deployment engineering skill for the OFBiz Assistant platform. Use
  when the user asks to deploy, verify, restart, scale, containerize, apply
  secrets, or roll back any OFBiz Assistant component (OFBiz ERP, PostgreSQL,
  Redis, Qdrant, llama decision server, ofbiz-mcp, ofbiz-knowledge, domain
  agents, assistant, ofbiz-agent-frontend, LiteLLM proxy) on OpenShift. All
  source code is cloned from GitHub repositories — never from local host paths.
  OpenShift connection values ($OC_TOKEN/$OC_SERVER) come from the shell
  environment or a user prompt — never from .env, never in a Secret or pod.
  Enforces approval gates for installs and git, openshift/secrets.yaml hygiene,
  PVCs, idempotency, and per-task verification.
license: MIT
version: 1.8.0
metadata:
  author: ameersoftware
  owner: lsameerdheen
  domain: ofbiz-assistant
  platform: openshift
  tags:
    - deployment
    - openshift
    - kubernetes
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
  required-tools: [oc, docker, git]
  optional-tools: [cuda, podman]
  openshift-shell-env:
    # Must already be in the shell env OR the skill prompts the user
    # (NOT read from .env; NEVER put in a Secret or pod spec)
    - OC_TOKEN
    - OC_SERVER
    # Optional, derived or defaulted; prompted only if needed
    - OC_NAMESPACE
    - OC_PROJECT
    - OC_APPS_DOMAIN
    - OC_IMAGE_REGISTRY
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
    - openshift deployment
    - deploy to openshift
    - openshift secrets
    - oc login
    - restart pods
    - scale pods
    - deploy litellm on openshift
    - rollback openshift deployment
  approval-gates:
    - install-dependencies
    - git-commit-push
  sections:
    instructions: "## Instructions"
    examples: "## Examples"
  examples:
    - "Deploy the OFBiz ERP to OpenShift"
    - "Apply the OpenShift secrets"
    - "Deploy Redis and Qdrant PVCs on OpenShift"
    - "Deploy LiteLLM proxy with UI Route on OpenShift"
    - "Roll back the OpenShift deployment"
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

# SKILL: OFBiz Assistant — OpenShift Deployment

## 0. METADATA (visible summary)

| Field | Value |
| :--- | :--- |
| **Name** | `ofbiz-assistant-openshift` |
| **Version** | `1.8.0` |
| **Author** | `ameersoftware` |
| **Owner** | `lsameerdheen` |
| **License** | `MIT` |
| **Platform** | OpenShift (`oc`) |
| **Tags** | deployment, openshift, kubernetes, ofbiz, containerization |
| **Components** | `ofbiz-erp`, `postgres`, `redis`, `qdrant`, `llama-decision-server`, `ofbiz-mcp`, `ofbiz-knowledge`, `domain-agents`, `assistant`, `ofbiz-agent-frontend`, `litellm-proxy` |
| **Infrastructure** | `postgres` (ERP DB), `redis` (context management), `qdrant` (vector DB) |
| **Required tools** | `oc`, `docker`, `git` |
| **Optional tools** | `cuda`, `podman` |
| **OpenShift shell env** | `$OC_TOKEN`, `$OC_SERVER` (from shell env or user prompt — **never** in `.env` or Secrets) |
| **OpenShift secrets file** | `openshift/secrets.yaml` (template: `openshift/secrets.yaml.template`) |
| **Secret env vars** | `GITHUB_PAT`, `NVIDIA_API_KEY`, `POSTGRES_PASSWORD`, `OFBIZ_PASSWORD`, `OFBIZ_API_KEY`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD` |
| **Approval gates** | install dependencies, git commit/push |
| **Allowed tools** | `Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep` |
| **Source repo (ERP)** | `github.com/lsameerdheen/erp` @ `MSM` |
| **Source repo (Assistant)** | `github.com/lsameerdheen/ofbizassitance` @ `master` |
| **LiteLLM UI** | enabled, externally exposed via OpenShift Route (`/ui`) |

## 1. RULES (apply to every task)

* **R1 – Approval gate (install / destructive):** If any dependency (CLI, CUDA, etc.) is missing, **stop and ask for approval** before installing. Never auto-install.
* **R2 – Approval gate (git):** Do **not** `git commit` or `git push` until the user explicitly approves. Show the diff and proposed commit message first.
* **R3 – Secrets:** Never write tokens, PATs, API keys, or DB passwords in plaintext into prompts, manifests, or code. Reference them via `secretKeyRef` from `openshift/secrets.yaml`. Never print secret values in output — reference by name/key only.
* **R4 – Idempotency:** Before creating a resource (BuildConfig, Deployment, Service, Route, Secret, PVC), check if it already exists. If it exists, reuse or patch it — do not create duplicates.
* **R5 – Verification:** Every deployment task ends with pod state checks, health checks / smoke tests, and a report of the Route URL.
* **R6 – Rollback:** Record the resource names created. If a task fails, report the failing step and the resources created so they can be rolled back.
* **R7 – Scope:** Do **not** run `docker compose` commands in this skill.
* **R8 – GitHub-only source:** All source code — OFBiz framework and all assistant components — is cloned from the GitHub repositories listed in §2.1. **Never** read, copy, build, or run source from a local host directory.
* **R9 – Stateful data volumes:** Postgres, Redis, and Qdrant hold state. Always provision PersistentVolumeClaims (PVCs). Never deploy them with ephemeral storage.
* **R10 – LiteLLM UI exposure:** The LiteLLM proxy UI must be enabled and reachable externally via an OpenShift Route to port `4000` (`/ui`). Credentials come from `litellm-secret` (§3.0) — never inline in manifests (R3).
* **R11 – OpenShift secrets file is the single source:** All in-cluster secrets live in `openshift/secrets.yaml` (§3.0). Every Deployment references these Secret names; never create ad-hoc secrets inline or commit real values.
* **R12 – OC connection from env or user prompt only:** `OC_TOKEN` and `OC_SERVER` must be present in the shell environment (`$OC_TOKEN`, `$OC_SERVER`). They are **never** read from `.env`, **never** stored in a k8s `Secret`, and **never** injected into pods. If missing, **stop and ask the user to enter them** (masked input recommended) before running any `oc` command.

## 2. SOURCE REPOSITORIES & PREREQUISITES

### 2.1 Source repositories (clone these; do not use local paths)

| Repo | URL | Branch | Contents |
| :--- | :--- | :--- | :--- |
| **erp** | `github.com/lsameerdheen/erp` | `MSM` | OFBiz framework (`framework/`, `applications/`, `gradlew`, etc.) |
| **ofbizassitance** | `github.com/lsameerdheen/ofbizassitance` | `master` | `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/` |

Clone with `$GITHUB_PAT` over HTTPS (R3):

```bash
git clone -b MSM    https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/erp.git
git clone -b master https://x-access-token:$GITHUB_PAT@github.com/lsameerdheen/ofbizassitance.git
```

Always `git pull --ff-only` before building.

### 2.2 Prerequisites check (run first)

* `git` available; both repos accessible; `$GITHUB_PAT` available in env or prompt.
* `oc` CLI available; `docker` available for building images.
* CUDA node / GPU support only if OpenShift llama task is selected.
* A default StorageClass available for Postgres/Redis/Qdrant PVCs.
* **`$OC_TOKEN` and `$OC_SERVER` present in shell env, or user prompted for them (R12).**
* `openshift/secrets.yaml` prepared (§3.0).

If any required tool is missing → apply R1. Confirm the OpenShift project/namespace and list existing resources (`oc get all`) before any change (R4).

## 3. OPENSHIFT DEPLOYMENT STEPS

Operator-shell env is used for the `oc` connection only (R12). Pod-side values flow through `openshift/secrets.yaml` (§3.0). Commands show variable names, not values (R3).

### 3.0 Connection + Secret setup (run BEFORE any deploy — R11, R12)

**Step A — verify OpenShift connection env vars (R12):**
Check `$OC_TOKEN` and `$OC_SERVER`. If either is empty, stop and ask the user:
> "OpenShift login required. Please provide:
> * `OC_TOKEN` (masked)
> * `OC_SERVER` (e.g., `https://api.<cluster>.p1.openshiftapps.com:6443`)"

Set them for this session only (do not write to `.env`, do not echo token, do not put in any Secret):

```bash
export OC_TOKEN='<user-entered-token>'
export OC_SERVER='<user-entered-server>'
```

**Step B — log in:**

```bash
oc login --token="$OC_TOKEN" --server="$OC_SERVER"
```

**Step C — resolve / confirm namespace:**

```bash
export OC_NAMESPACE="${OC_NAMESPACE:-${OC_PROJECT:-ofbiz-assistant}}"
oc project "$OC_NAMESPACE" || oc new-project "$OC_NAMESPACE"
```

Derive `OC_APPS_DOMAIN` from `OC_SERVER` (strip `api.` prefix, keep cluster domain + `apps` subdomain), and set `OC_IMAGE_REGISTRY=image-registry.openshift-image-registry.svc:5000` if unset.

**Step D — apply the secrets file (idempotent — R4):**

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

**Verify keys present (names only — R3):**

```bash
for s in ofbiz-db-secret ofbiz-app-secret redis-secret qdrant-secret systemone-secret litellm-secret; do
  echo "== $s =="
  oc get secret "$s" -n "$OC_NAMESPACE" -o jsonpath='{.data}' | tr ',' '\n' | cut -d: -f1
done
```

If any placeholder (`REPLACE_ME`, `CHANGE`, `TBD`) remains → stop (R1/R3).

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

### 3.1 Deployment 1 — Infrastructure + OFBiz ERP server

* **PostgreSQL** — Deployment + Service + Route + PVC; env from `ofbiz-db-secret`; create DBs from pod-side DB-name keys.
* **Redis** — Deployment + Service + PVC; `--requirepass` from `redis-secret/REDIS_PASSWORD`.
* **Qdrant** — Deployment + Service + PVC; `QDRANT__SERVICE__API_KEY` from `qdrant-secret/QDRANT_API_KEY`.
* **OFBiz ERP** (`erp@MSM`) — clone, edit `framework/entity/config/entityengine.xml` to point at `postgres` (`ofbiz-db-secret`), build image, init `gradlew cleanAll loadAll`, run; env from `ofbiz-app-secret`; record the OFBiz Route.

### 3.2 Deployment 1 verification — pod state

* For `postgres`, `redis`, `qdrant`, `ofbiz`, `systemone`: confirm exactly **1 pod** is running (scale up if 0, scale down if >1).
* Verify OFBiz responds on its Route; Redis answers `PING`; Qdrant `/healthz` returns `ok`.

### 3.3 Deployment 2 — llama decision-model server

* Install `llama-serve` for CUDA (R1 approval required). Start:
  ```bash
  llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192
  ```
  exposed on `0.0.0.0:9931`.
* Smoke test with a `choice`/`noul`/`score` request and confirm the response.

### 3.4 Deployment 3 — OFBiz Assistant components (`ofbizassitance@master`)

1. **Discovery (do NOT deploy yet):** Clone repo, list existing resources in namespace, map top-level folders (`agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/`), and report discovered domains.
2. **Domain agents** *(requires `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`)*: Build separate images, push to `$OC_IMAGE_REGISTRY/$OC_NAMESPACE`, deploy Deployment + Service + probes.
3. **`ofbiz-mcp` server** *(requires `ofbiz-app-secret`, `redis-secret`)*: Configure `OFBIZ_MODE=remote`, `OFBIZ_BASE_URL` (OFBiz Route), `REDIS_URL`. Fail fast if `OFBIZ_BASE_URL` is missing. Commit/push only after R2 approval.
4. **`ofbiz-knowledge` MCP server** *(requires `qdrant-secret`)*: Containerize, deploy Deployment + Service + Route, wire to OFBiz, MCP server, and Qdrant.
5. **`assistant` module** *(requires `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`)*: Containerize, wire to OFBiz Route, Redis, Qdrant, and SystemOne.
6. **`ofbiz-agent-frontend`**: Containerize as Node.js image, create BuildConfig + Deployment + Service + Route, wire to domain agents, MCP, Knowledge MCP, and LiteLLM proxy. Report external Route URL (`${OC_APPS_DOMAIN}`).

### 3.5 LiteLLM proxy (UI enabled per R10) *(requires `litellm-secret`)*

* Create `litellm-proxy/` with `Dockerfile` + `config.yaml`:
  ```yaml
  model_list:
    - model_name: lms-nvidia-nims
      litellm_params:
        model: openai/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning
        api_base: https://integrate.api.nvidia.com/v1
        api_key: os.environ/NVIDIA_API_KEY   # R3: no plaintext
        timeout: 3600
  ```
* Verify `litellm-secret` exists from §3.0 (`oc get secret litellm-secret -n "$OC_NAMESPACE"`).
* Build image, push to `$OC_IMAGE_REGISTRY/$OC_NAMESPACE/litellm`.
* Wire all 8 keys from `litellm-secret` via `secretKeyRef`.
* Create Route to port `4000`; UI URL: `https://<route>-${OC_NAMESPACE}.${OC_APPS_DOMAIN}/ui`.
* Verify `curl https://<litellm-route>/health` → ok; UI login; smoke call to `lms-nvidia-nims`.

### 3.6 Final commit (only after R2 approval)

* Stage Dockerfiles, OpenShift manifests, `openshift/secrets.yaml.template` (placeholders only), `openshift/configmap.yaml`, and code changes.
* Never stage `openshift/secrets.yaml` or `.env` with real values (R3/R11).
* Show diff and proposed commit message; obtain approval before pushing with `$GITHUB_PAT`.

### 3.7 OpenShift teardown / rollback (run only on request)

* `oc delete` resources created in §3.0–3.5 by name, including all 6 Secrets (`ofbiz-db-secret`, `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`, `litellm-secret`) and Postgres/Redis/Qdrant PVCs.
* Warn that PVC deletion destroys state. Confirm namespace is clean.

## 4. REPORTING FORMAT

For every task, report:
* **(a)** Platform: OpenShift
* **(b)** Connection source: `$OC_TOKEN` / `$OC_SERVER` from shell env or prompted
* **(c)** Repos cloned (name / branch / commit SHA)
* **(d)** Prerequisites missing + approval status
* **(e)** Resources created (Deployment/Service/Route/PVC, name/kind/URL)
* **(f)** Smoke tests (Redis `PING`, Qdrant `/healthz`, LiteLLM `/health`)
* **(g)** LiteLLM UI URL (credentials by reference only — R3)
* **(h)** Secrets applied (§3.0, names only)
* **(i)** Commit SHA if any
* **(j)** Rollback command (`oc delete ...`)

## Instructions

1. **Verify `$OC_TOKEN` and `$OC_SERVER` in shell env (R12).** If missing, stop and prompt the user (masked). Never read from `.env` or store in a Secret.
2. **Log in and resolve namespace:** `oc login --token="$OC_TOKEN" --server="$OC_SERVER"`.
3. **Clone repos from GitHub (§2.1)** — never use local host paths (R8).
4. **Prerequisites check (§2.2).** If anything is missing, stop and ask for approval (R1).
5. **Apply `openshift/secrets.yaml` (§3.0)** and verify key names only (R3, R11).
6. **Deploy in dependency order:** `postgres`, `redis`, `qdrant` → `ofbiz` → `llama` → domain agents, `ofbiz-mcp`, `ofbiz-knowledge`, `assistant`, `ofbiz-agent-frontend`, `litellm`.
7. **Persistence:** Always use PVCs for Postgres, Redis, and Qdrant (R9).
8. **Approval gates:** Pause at installs (R1) and `git commit`/`push` (R2).
9. **Verify** pod counts, Routes, and smoke tests (R5); **report** using §4.

### Guardrails
* Never deploy before `$OC_TOKEN` and `$OC_SERVER` are verified (R12).
* Never put `OC_TOKEN` or `OC_SERVER` into `.env`, a k8s Secret, or a pod spec (R12).
* Never run `docker compose` commands in this skill (R7).
* Never create ad-hoc OpenShift secrets — always use `openshift/secrets.yaml` (R11).
* Never commit `openshift/secrets.yaml` with real values — only `.template` (R3/R11).
* Never deploy Redis/Qdrant/Postgres with ephemeral storage (R9).

## Examples

### Example 1 — OpenShift, env vars already set
> **User:** "Deploy the OFBiz Assistant to OpenShift."
> **Assistant:** "`$OC_TOKEN` and `$OC_SERVER` are set in your shell. I'll run `oc login --token="$OC_TOKEN" --server="$OC_SERVER"`, confirm the namespace, apply `openshift/secrets.yaml`, then deploy."

### Example 2 — OpenShift, env vars missing
> **User:** "Deploy the OFBiz ERP to OpenShift."
> **Assistant:** "`$OC_TOKEN` / `$OC_SERVER` are not set in the shell. Please enter them (token masked):
> * `OC_TOKEN`: `********`
> * `OC_SERVER`: `https://api.<cluster>.p1.openshiftapps.com:6443`
> I'll use them for `oc login` only — they will not be written to `.env` or any Secret."

### Example 3 — Apply OpenShift secrets
> **User:** "Set up the OpenShift secrets."
> **Assistant:** "I'll verify `openshift/secrets.yaml` exists, run `oc apply -f openshift/secrets.yaml -n $OC_NAMESPACE`, and confirm all six secrets exist with no placeholders (names only — no values printed). Proceeding?"