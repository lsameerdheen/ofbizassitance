---
name: ofbiz-assistant-local-docker-deployment
description: >
  Local Docker deployment skill for the OFBiz Assistant platform (OFBiz ERP,
  PostgreSQL, Redis, Qdrant, llama decision server, ofbiz-mcp, ofbiz-knowledge,
  domain agents, assistant, ofbiz-agent-frontend, LiteLLM proxy). All source
  code is cloned from GitHub repositories — never from local host paths.
  Enforces .env-first loading, approval gates for installs and git, secret
  hygiene, idempotency, named volumes, and per-task verification.
license: MIT
version: 2.0.0
metadata:
  author: ameersoftware
  owner: lsameerdheen
  domain: ofbiz-assistant
  platform: local-docker
  required-tools: [docker, docker-compose, git]
  optional-tools: [cuda, nvidia-container-toolkit, podman]
  host-run-tools: []
---

# SKILL: OFBiz Assistant — Local Docker Deployment

Lean entry point using **progressive disclosure**: load supporting files in `references/` and `assets/` only when executing that specific step.

## Supporting Files (Load on Demand)
| File | When to Load |
|---|---|
| `references/repositories-and-prerequisites.md` | Before cloning repos or checking Docker/CUDA prerequisites |
| `references/env-keys.md` | When validating or prompting for `.env` keys |
| `references/component-configuration.md` | When configuring PostgreSQL, Redis, Qdrant, OFBiz ERP, llama, or app containers |
| `references/examples.md` | When you need sample prompts, verification output, or rollback examples |
| `assets/.env.template` | When generating a missing `.env` file for the user |
| `assets/docker-compose.yml` | When writing or updating the local Compose stack |
| `assets/litellm-config.yaml` | When setting up the LiteLLM proxy container |

## Rules (Apply to Every Task)
- **R1 – Scope:** Local Docker path only. Do **not** run `oc` commands.
- **R2 – Approval gate (install):** If any dependency (`docker`, `docker compose`, `git`, CUDA) is missing, stop and ask for approval before installing.
- **R3 – Approval gate (git):** Never `git commit` or `git push` without explicit approval. Show diff and proposed commit message first.
- **R4 – Secrets:** Never inline or print secret values (PATs, API keys, passwords). Reference by variable name only.
- **R5 – Idempotency:** Check if containers/volumes already exist before creating; reuse or patch instead of duplicating.
- **R6 – Verification:** End every deployment with health checks / smoke tests and report URLs.
- **R7 – Rollback:** Record created resources. On failure, report the failing step and offer `docker compose --env-file .env down -v`.
- **R8 – No host-side runtime:** Never run `gradlew`, `java`, `node`, or `npm` on the host. Host runs only `docker`, `docker compose`, and `git`.
- **R9 – GitHub-only source:** Clone from GitHub only (`references/repositories-and-prerequisites.md`). Never read, copy, or build from local host paths.
- **R10 – Persistent volumes:** Always use named volumes (`pgdata`, `redisdata`, `qdrantdata`) for stateful services.
- **R11 – LiteLLM UI:** Enable and expose LiteLLM UI on port `4000` (`/ui`) using credentials from `.env`.
- **R12 – `.env` first:** Every `docker compose` command uses `--env-file .env`. If `.env` is missing or keys are empty, load `references/env-keys.md` and prompt the user before proceeding.

## Workflow
1. **Verify `.env`:** Check `.env` in working directory. If missing/incomplete, read `references/env-keys.md` and prompt using `assets/.env.template`.
2. **Clone Repos:** Read `references/repositories-and-prerequisites.md` and clone/pull `erp@MSM` and `ofbizassitance@master` using `$GITHUB_PAT`.
3. **Prerequisites Check:** Confirm `docker`, `docker compose` (v2), and `git`. Pause for approval (R2) if anything is missing.
4. **Configure Stack:** Copy/adapt `assets/docker-compose.yml` and `assets/litellm-config.yaml`. Read `references/component-configuration.md` if modifying entityengine.xml, llama, or app wiring.
5. **Deploy:** Run `docker compose --env-file .env up -d --build`.
6. **Verify:** Check `docker compose ps` and run smoke tests (Redis `PING` → `PONG`, Qdrant `/healthz` → ok, LiteLLM `/health` → ok + `/ui`, OFBiz & MCP reachability).
7. **Report:** Provide platform (`Local Docker`), `.env` status (names only), repo SHAs, missing prereqs, created services/ports, smoke test results, LiteLLM UI URL, commit SHA (if any), and rollback command.

## On Failure
Stop immediately, report the failing step and created resources (R7), and offer:
```bash
docker compose --env-file .env down -v
```
*(Warn that `-v` deletes `pgdata`, `redisdata`, and `qdrantdata`.)*
