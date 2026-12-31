# Environment Keys Reference (`.env`)

Used by **Local Docker only** (git-ignored). Every `docker compose` command passes `--env-file .env`.

## Required Pod-Side Keys
- **PostgreSQL:** `POSTGRES_USER`, `POSTGRES_PASSWORD`, `OFBIZ_DB_NAME`, `OFBIZ_DB_OLAP_NAME`, `OFBIZ_DB_TENANT_NAME`, `OFBIZ_DB_PORT`
- **OFBiz ERP:** `OFBIZ_USER`, `OFBIZ_PASSWORD`, `OFBIZ_API_KEY`, `OFBIZ_MODE`, `OFBIZ_BASE_URL`
- **Redis (Context Management):** `REDIS_PASSWORD`, `REDIS_PORT`, `REDIS_URL`
- **Qdrant (Vector DB):** `QDRANT_API_KEY`, `QDRANT_PORT`, `QDRANT_URL`, `QDRANT_COLLECTION`
- **LiteLLM Proxy:** `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD`, `NVIDIA_API_KEY`, `PRISMA_HEALTH_WATCHDOG_ENABLED`, `USE_PRISMA_MIGRATE`, `DISABLE_SCHEMA_UPDATE`, `PYTHONUTF8`
- **Agents & MCP:** `MCP_BASE_URL`, `SYSTEMONE_API_URL`, `SYSTEMONE_API_KEY`, `AGENT_MODEL`

## Secret Keys (Never Print Values)
`GITHUB_PAT`, `NVIDIA_API_KEY`, `POSTGRES_PASSWORD`, `OFBIZ_PASSWORD`, `OFBIZ_API_KEY`, `REDIS_PASSWORD`, `QDRANT_API_KEY`, `LITELLM_MASTER_KEY`, `UI_USERNAME`, `UI_PASSWORD`, `SYSTEMONE_API_KEY`.

## Verification Command (Key Names Only)
```bash
grep -E '^[A-Z0-9_]+=.+' .env | cut -d= -f1 | sort
```
If any key is missing or empty, stop and prompt the user for the missing values before running `docker compose`.
