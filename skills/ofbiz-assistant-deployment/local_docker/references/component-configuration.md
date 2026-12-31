# Component Configuration Details (Local Docker)

## 1. Infrastructure Containers
- **PostgreSQL (`postgres`):** Official `postgres:16` image. Uses `POSTGRES_USER` and `POSTGRES_PASSWORD` from `.env`. Init script creates `OFBIZ_DB_NAME`, `OFBIZ_DB_OLAP_NAME`, `OFBIZ_DB_TENANT_NAME` (UTF8, template0) and grants ALL to `ofbiz`. Named volume: `pgdata`.
- **Redis (`redis`):** Official `redis:7` image (or `redis/redis-stack-server` if RedisJSON/RediSearch needed). Run with `--requirepass ${REDIS_PASSWORD} --appendonly yes`. Never run without auth. Named volume: `redisdata`.
- **Qdrant (`qdrant`):** Official `qdrant/qdrant:latest` image. HTTP on `6333`, gRPC on `6334`. Set `QDRANT__SERVICE__API_KEY=${QDRANT_API_KEY}`. Named volume: `qdrantdata` at `/qdrant/storage`.

## 2. OFBiz ERP (`erp@MSM`)
- Build Dockerfile from cloned `erp/` running `gradlew cleanAll loadAll` during image build, entrypoint `gradlew ofbiz`.
- Update `framework/entity/config/entityengine.xml` datasources `localpostgres{,olap,tenant}` to `jdbc:postgresql://postgres:${OFBIZ_DB_PORT}/<db>` using `${POSTGRES_USER}` / `${POSTGRES_PASSWORD}`.
- Only commit changes back to `erp@MSM` after showing diff and receiving explicit approval (R3); otherwise apply inside build context.
- Expose `8080` / `8443` on the Compose network. Depends on `postgres` with healthcheck.

## 3. llama Decision-Server Container
- Image with `llama-server-cuda` (or CPU `llama-server` fallback if CUDA install is not approved).
- Command: `llama-server -hf LiquidAI/d1-2B-GGUF:Q8_0 -b 8192 -ub 8192` exposed on `0.0.0.0:9931`.
- Smoke test a `choice`/`noul`/`score` request to `http://llama:9931`.

## 4. Application Containers (`ofbizassitance@master`)
For `ofbiz-mcp/`, `ofbiz-knowledge/`, `agents/<domain>/`, `assistant/`, `ofbiz-agent-frontend/`, and `litellm-proxy/`:
- Build from cloned repo folder; every container declares `env_file: .env` and uses `${VAR}` interpolation (no hardcoded values).
- Set `OFBIZ_MODE=remote` (sibling container).
- Publish host ports only for UI-facing components (`ofbiz-agent-frontend`, LiteLLM UI on `4000`).

## 5. LiteLLM Proxy (`litellm`)
- Uses `ghcr.io/berriai/litellm:main-latest` with `assets/litellm-config.yaml` mounted at `/app/config.yaml`.
- Command: `--config /app/config.yaml --port 4000`.
- Verify `curl http://localhost:4000/health` → ok, and UI login at `http://localhost:4000/ui`.

## 6. Smoke Test Checklist
```bash
docker compose --env-file .env ps
redis-cli -h redis -a "$REDIS_PASSWORD" ping
curl -sf "$QDRANT_URL/healthz"
curl -sf "http://localhost:4000/health"
```
