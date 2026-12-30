# Local Docker deployment — OFBiz ERP + PostgreSQL

Deploys the OFBiz ERP server and its PostgreSQL database as containers on the dedicated Docker network `ofbiz-local`, following `skills/ofbiz-assistant-deployment/SKILL.md` (v1.1.0) sections 3.1, 3.2, and 3.5.

- **R9 (no host runtime):** Java/Gradle run only inside containers. The host runs only `docker`, `docker compose`, `git`.
- **R8 (scope):** No `oc` commands are used in this path.
- **R4 (secrets):** `OFBIZ_DB_PASSWORD` and `OFBIZ_PASSWORD` live in `deploy/local/.env` (excluded by `.gitignore` here and by root `.gitignore`). Never commit `.env` or print its values.

## Services

| Service | Container | Internal URL | Host URL | Purpose |
|---|---|---|---|---|
| `postgres` | `ofbiz-local-postgres` | `jdbc:postgresql://postgres:5432/{ofbiz,ofbizolap,ofbiztenant}` (user `ofbiz`) | not published (avoids clash with host Postgres on `127.0.0.1:5432`) | PostgreSQL 16 with UTF8 `template0` databases and ALL granted to `ofbiz` |
| `ofbiz` | `ofbiz-local-erp` | `http://ofbiz:8080`, `https://ofbiz:8443` | `http://localhost:8080`, `https://localhost:8443` | OFBiz ERP (`gradlew ofbiz` entrypoint) |

## Commands (from `deploy/local/`)

```powershell
# Validate configuration (do not share output — it expands env passwords)
docker compose config --quiet

# Build and start (first build compiles OFBiz inside the image; first start runs loadAll once)
docker compose up -d --build

# Status and logs
docker compose ps
docker compose logs -f ofbiz

# Restart OFBiz without wiping data (loadAll is skipped because status_item already has rows)
docker compose restart ofbiz

# Rollback (removes containers and network; omit -v to keep database data)
docker compose down
# Full destructive reset (removes database volume too):
# docker compose down -v
```

## Data initialization behavior

- `gradlew cleanAll` runs during image build and only cleans Gradle build artifacts.
- `loadAll` requires a live database, so it cannot run during `docker build` against `postgres:5432`. Instead, `ofbiz-entrypoint.sh` runs it on container startup only when `ofbiz.public.status_item` is empty/missing (fresh DB), then starts `gradlew ofbiz`.
- Set `OFBIZ_FORCE_LOAD_DATA=1` in `.env` and run `docker compose up -d --force-recreate ofbiz` only if you want to force data load again.
