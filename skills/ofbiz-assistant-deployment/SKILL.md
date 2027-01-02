---
name: ofbiz-assistant-deployment
description: >
  Master deployment router skill for the OFBiz Assistant platform. Use when the
  user asks to deploy, verify, restart, scale, containerize, apply secrets, or
  roll back any OFBiz Assistant component (OFBiz ERP, PostgreSQL, Redis, Qdrant,
  llama decision server, ofbiz-mcp, ofbiz-knowledge, domain agents, assistant,
  ofbiz-agent-frontend, LiteLLM proxy). Automatically detects or asks for the
  target deployment environment and delegates execution to either
  local-docker/SKILL.md or openshift/SKILL.md.
license: MIT
version: 2.0.0
metadata:
  author: ameersoftware
  owner: lsameerdheen
  domain: ofbiz-assistant
  role: router
  platforms: [local-docker, openshift]
  sub-skills:
    local-docker:
      path: local-docker/SKILL.md
      name: ofbiz-assistant-local-docker
    openshift:
      path: openshift/SKILL.md
      name: ofbiz-assistant-openshift
  tags:
    - deployment
    - router
    - docker
    - openshift
    - ofbiz
    - containerization
  triggers:
    - deploy ofbiz
    - deploy ofbiz assistant
    - local docker deployment
    - docker compose deployment
    - openshift deployment
    - deploy to openshift
    - openshift secrets
    - oc login
    - restart containers
    - restart pods
    - scale pods
    - containerize agent
    - deploy litellm
    - rollback deployment
  allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# SKILL: OFBiz Assistant Deployment (Router)

This is the **entry-point skill** for deploying and operating the OFBiz Assistant platform. Its sole responsibility is to determine the target deployment environment and hand off execution to the matching platform-specific skill file.

## Sub-Skills

| Platform | Skill File | Skill Name | Primary Tooling | Config / Secret Source |
| :--- | :--- | :--- | :--- | :--- |
| **Local Docker** | [`local-docker/SKILL.md`](./local-docker/SKILL.md) | `ofbiz-assistant-local-docker` | `docker`, `docker compose`, `git` | `.env` (git-ignored) |
| **OpenShift** | [`openshift/SKILL.md`](./openshift/SKILL.md) | `ofbiz-assistant-openshift` | `oc`, `docker`, `git` | `$OC_TOKEN`/`$OC_SERVER` (shell env) + `openshift/secrets.yaml` |

## Shared Rules (Apply Before Routing)

- **No mixed tooling:** Never run `oc` commands during a Local Docker deployment, and never run `docker compose` commands during an OpenShift deployment.
- **GitHub-only source:** Both sub-skills clone source exclusively from `github.com/lsameerdheen/erp` (`MSM`) and `github.com/lsameerdheen/ofbizassitance` (`master`). Never use local host source directories.
- **Secret hygiene:** Never print, echo, or commit secret values in plaintext.
- **Approval gates:** Both sub-skills require explicit user approval before installing missing dependencies or running `git commit` / `git push`.
- **Deployment topology (standing rule):** One component = one Deployment = one pod = one container. Never add an alternate or extra container/variant for a component.
- **OpenShift clean redeploy (standing rule):** Before redeploying, delete all pods and Deployments except `ofbiz-postgres` (the persistent store for OFBiz). If OFBiz data already exists in PostgreSQL, start the `ofbiz` server from that database without rebuilding or reloading it. Everything else is a clean deploy from the canonical source.
- **Build pod & registry hygiene (standing rule):** Always use fresh build pods (`oc start-build`) for builds. Once a build completes (or is cancelled/failed), delete its build pod so no build pods linger. Keep only the current image in each OpenShift ImageStream and remove older images from the internal image registry.

## Instructions

1. **Determine the target deployment environment:**
   - **Explicit user intent:** If the user explicitly mentions `local`, `docker`, `docker compose`, or `localhost` → select **Local Docker**. If the user mentions `openshift`, `oc`, `cluster`, `route`, `pvc`, `pod`, or `openshift/secrets.yaml` → select **OpenShift**.
   - **Environment auto-detection (only if intent is ambiguous):**
     - If `$OC_TOKEN` and `$OC_SERVER` are set in the shell (or an active `oc whoami` session exists) and the user did not ask for local → propose **OpenShift** and confirm.
     - If a `docker-compose.yml` or `.env` is present in the working directory and `$OC_TOKEN`/`$OC_SERVER` are unset → propose **Local Docker** and confirm.
   - **Otherwise, stop and ask the user:**
     > "Which deployment environment should I use?
     > 1. **Local Docker** (`local-docker/SKILL.md`)
     > 2. **OpenShift** (`openshift/SKILL.md`)"
   - If the user requests an unsupported cloud platform, inform them and default to **Local Docker** unless approved otherwise.

2. **Load the chosen sub-skill immediately:**
   - For **Local Docker:** Read [`local-docker/SKILL.md`](./local-docker/SKILL.md) in full and follow every rule, prerequisite check, `.env` flow, deployment step, smoke test, and reporting format defined there.
   - For **OpenShift:** Read [`openshift/SKILL.md`](./openshift/SKILL.md) in full and follow every rule, `$OC_TOKEN`/`$OC_SERVER` verification, `openshift/secrets.yaml` setup, deployment step, Route verification, and reporting format defined there.

3. **Do not duplicate or improvise steps:** Once routed, treat the selected sub-skill as the single source of truth for the rest of the session.

## Examples

### Example 1 — User specifies Local Docker
> **User:** "Deploy the OFBiz ERP locally with Docker."
> **Agent:** Detected environment: **Local Docker**. Loading `local-docker/SKILL.md` (`ofbiz-assistant-local-docker`) to verify `.env` and proceed.

### Example 2 — User specifies OpenShift
> **User:** "Apply the OpenShift secrets and deploy LiteLLM."
> **Agent:** Detected environment: **OpenShift**. Loading `openshift/SKILL.md` (`ofbiz-assistant-openshift`) to verify `$OC_TOKEN`/`$OC_SERVER` and `openshift/secrets.yaml`.

### Example 3 — Ambiguous environment
> **User:** "Deploy the OFBiz Assistant."
> **Agent:** "Which deployment environment should I use?
> 1. **Local Docker** (`local-docker/SKILL.md`)
> 2. **OpenShift** (`openshift/SKILL.md`)"