# OpenShift Deployment Runbook

## Deployment 1 — Infrastructure + OFBiz ERP
- `postgres`: Deployment + Service + Route + PVC; env from `ofbiz-db-secret`; init DBs.
- `redis`: Deployment + Service + PVC; `--requirepass` from `redis-secret/REDIS_PASSWORD`.
- `qdrant`: Deployment + Service + PVC; `QDRANT__SERVICE__API_KEY` from `qdrant-secret/QDRANT_API_KEY`.
- `ofbiz` (`erp@MSM`): Update `entityengine.xml` for `postgres`, build image (`gradlew cleanAll loadAll`), run `gradlew ofbiz`, wire `ofbiz-db-secret` + `ofbiz-app-secret`.
- **Verify:** Exactly 1 pod running for `postgres`, `redis`, `qdrant`, `ofbiz`, `systemone`; OFBiz Route responds; Redis `PING`; Qdrant `/healthz`.

## Deployment 2 — `llama` Decision-Model Server
- Request R2 approval before CUDA install.
- Run `llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192` on `0.0.0.0:9931` and smoke test `choice`/`noul`/`score`.

## Deployment 3 — OFBiz Assistant Components (`ofbizassitance@master`)
1. **Discovery:** List namespace resources and map `agents/<domain>/`, `ofbiz-agent-frontend/`, `ofbiz-mcp/`, `ofbiz-knowledge/`, `assistant/`.
2. **Domain Agents:** Separate image per domain, push to internal registry, Deployment + Service + probes; wire `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`.
3. **ofbiz-mcp:** Support `OFBIZ_MODE=local|remote` (fail fast if remote without `OFBIZ_BASE_URL`), wire `ofbiz-app-secret` + `redis-secret`.
4. **ofbiz-knowledge:** Containerize, Deployment + Service + Route, wire `qdrant-secret`.
5. **assistant:** Containerize, `OFBIZ_MODE=remote`, wire `ofbiz-app-secret`, `redis-secret`, `qdrant-secret`, `systemone-secret`.
6. **ofbiz-agent-frontend:** Node.js BuildConfig + Deployment + Service + Route wired to agents, MCPs, and LiteLLM.
7. **LiteLLM Proxy:** Create `litellm-proxy/` with `assets/litellm-config.yaml`, verify `litellm-secret`, push to registry, expose Route to port `4000` (`/ui`), verify `/health` and smoke call to `lms-nvidia-nims`.

## Git Commit & Push (R3 Gate)
Stage Dockerfiles, manifests, `openshift/secrets.yaml.template`, `openshift/configmap.yaml`, and code changes. **Never** stage `openshift/secrets.yaml` or `.env`. Show diff and get approval before pushing.

## Teardown / Rollback (§4.7)
Delete created Deployments, Services, Routes, BuildConfigs, the 6 Secrets, and Redis/Qdrant PVCs by name (warn that PVC deletion destroys state).
