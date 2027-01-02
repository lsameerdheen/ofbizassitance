---
name: ofbiz-assistant-openshift-deployment
description: >
  OpenShift deployment skill for the OFBiz Assistant platform (OFBiz ERP,
  PostgreSQL, Redis, Qdrant, llama decision server, ofbiz-mcp, ofbiz-knowledge,
  domain agents, assistant, ofbiz-agent-frontend, LiteLLM proxy). All source
  code is cloned from GitHub repositories — never from local host paths.
  Enforces shell-env OC login ($OC_TOKEN/$OC_SERVER), openshift/secrets.yaml
  single-source secrets, PVCs, approval gates, idempotency, and verification.
license: MIT
version: 2.0.0
metadata:
  author: ameersoftware
  owner: lsameerdheen
  domain: ofbiz-assistant
  platform: openshift
  required-tools: [oc, docker, git]
  optional-tools: [cuda, nvidia-container-toolkit]
  host-run-tools: []
---

# SKILL: OFBiz Assistant — OpenShift Deployment

Lean entry point using **progressive disclosure**: load supporting files in `references/` and `assets/` only when executing that specific step.

## Supporting Files (Load on Demand)
| File | When to Load |
|---|---|
| `references/repositories-and-prerequisites.md` | Before cloning repos or checking `oc`/Docker/CUDA prerequisites |
| `references/secrets-and-env.md` | When validating `$OC_TOKEN`/`$OC_SERVER`, secret maps, or pod-side keys |
| `references/deployment-runbook.md` | When executing Deployments 1–3, smoke tests, git push, or teardown |
| `references/examples.md` | When you need sample prompts, OC login prompts, or rollback examples |
| `assets/secrets.yaml.template` | When generating `openshift/secrets.yaml` with placeholders |
| `assets/deployment-ofbiz-mcp.yaml.template` | When creating an OpenShift `Deployment` referencing `secretKeyRef` |
| `assets/litellm-config.yaml` | When configuring the LiteLLM proxy model list |

## Rules (Apply to Every Task)
- **R1 – Scope:** OpenShift path only. Do **not** run `docker compose`.
- **R2 – Approval gate (install):** If any dependency (`oc`, `docker`, `git`, CUDA) is missing, stop and ask for approval before installing.
- **R3 – Approval gate (git):** Never `git commit` or `git push` without explicit approval. Show diff and proposed commit message first.
- **R4 – Secrets:** Never inline or print secret values. Reference by Secret/key name only.
- **R5 – Idempotency:** Check existing resources (`oc get all`) before creating; reuse or patch instead of duplicating.
- **R6 – Verification:** End every deployment with pod-state checks, smoke tests, and Route/URL reporting.
- **R7 – Rollback:** Record created resources. On failure, report the failing step and reference `references/deployment-runbook.md` teardown.
- **R8 – GitHub-only source:** Clone from GitHub only (`references/repositories-and-prerequisites.md`). Never read, copy, or build from local host paths.
- **R9 – Persistent storage:** Always use `PersistentVolumeClaim`s for Redis and Qdrant.
- **R10 – LiteLLM UI:** Enable and expose LiteLLM UI on port `4000` (`/ui`) via OpenShift Route using `litellm-secret`.
- **R11 – Single secrets source:** All in-cluster secrets live in `openshift/secrets.yaml` (6 Secrets). Never create ad-hoc secrets or commit real values.
- **R12 – OC connection hygiene:** `$OC_TOKEN` and `$OC_SERVER` come from shell env or user prompt only — never from `.env`, never in Secrets/pods.
- **R13 – Clean redeploy:** On redeploy, delete every pod and Deployment except `ofbiz-postgres` (OFBiz persistence). If OFBiz tables/data exist in PostgreSQL, start the `ofbiz` Deployment from that existing database — do not rebuild or reload OFBiz data. All other components are deployed clean from canonical GitHub manifests/images.
- **R14 – One container per component:** Each Deployment has exactly one container and one pod; never deploy an alternate container or extra variant alongside a component.
- **R15 – Fresh build pods & registry cleanup:** Builds always run in new build pods (`oc start-build`). After a build completes (or is cancelled/failed), delete the build pod. Remove older images from each ImageStream/internal registry so only the current image (and the active digest, if pinned) remains.

## Workflow
1. **Verify OC Auth:** Confirm `$OC_TOKEN` and `$OC_SERVER` in shell env; if missing, prompt user and run `oc login`.
2. **Namespace & Secrets:** Resolve `OC_NAMESPACE` and verify/apply the 6 Secrets in `openshift/secrets.yaml` (`references/secrets-and-env.md`).
3. **Clone Repos:** Read `references/repositories-and-prerequisites.md` and clone/pull `erp@MSM` and `ofbizassitance@master`.
4. **Deploy in Order:** Follow `references/deployment-runbook.md`: (1) Infra + OFBiz ERP, (2) `llama` decision server, (3) domain agents, MCPs, `assistant`, frontend, and LiteLLM proxy.
5. **Verify & Report:** Confirm pod counts, Redis `PING`, Qdrant `/healthz`, LiteLLM `/health` + `/ui`, Route URLs, secret names only, commit SHA (if any), and rollback command.

## On Failure
Stop immediately, report the failing step and created resources (R7), and offer the §4.7 teardown command from `references/deployment-runbook.md` *(warn that PVC deletion destroys Redis/Qdrant state)*.
