# Examples — Local Docker Deployment

## Example 1 — `.env` Present
**User:** "Use Local Docker. Deploy the OFBiz ERP."
**Assistant:** "I found `.env` in the working directory and all required pod-side keys are present. I'll clone `erp@MSM`, build, and start with `docker compose --env-file .env up -d --build`. Proceeding?"

## Example 2 — `.env` Missing
**User:** "Use Local Docker. Deploy the OFBiz Assistant."
**Assistant:** "`.env` is missing. Please provide the pod-side values (`POSTGRES_PASSWORD`, `OFBIZ_USER`, `OFBIZ_PASSWORD`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD`, `NVIDIA_API_KEY`, ...) or drop an `.env` file here."

## Example 3 — Clone from GitHub Only
**User:** "Deploy the OFBiz ERP locally."
**Assistant:** "I'll clone `github.com/lsameerdheen/erp` (`MSM`) into `deploy/local/erp/` and build from the clone. No local source path used. Approve?"

## Example 4 — Verification & Reporting
**User:** "Restart the local containers."
**Assistant:** "Local Docker (`.env` loaded): `postgres` up, `redis` up (`PING`→`PONG`), `qdrant` up (`/healthz`→`ok`), `ofbiz` up, `llama` up, `litellm` up (`/health`→`ok`, UI at `http://localhost:4000/ui`). Rollback: `docker compose --env-file .env down -v`."
