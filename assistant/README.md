# OFBiz Assistant

Self-contained FastAPI module in `assistant/` for OFBiz O2C assistance.

## Endpoints
- `POST /auth` - frontend auth forwarding (Basic -> OFBiz token)
- `POST /refresh` - refresh token forwarding
- `POST /chat` - decision-routed chat (System One + controller + human handoff)
- `POST /generateToken`, `POST /validateToken`, `POST /refreshToken`
- `GET/POST /healthz`

## Notes
- Uses existing OFBiz env/config names; no invented endpoints.
- System One unavailable -> deterministic fallback routing (still returns decision metadata).
- Human escalation writes `.eml` to `assistant/outbox/` (or `HANDOFF_OUTBOX`) and accepts follow-up via `action_id`.

## Docker

Files:
- `assistant/Dockerfile` — multi-stage `python:3.12-slim` build, non-root user (`appuser`), runs `uvicorn assistant.ofbizassistant:app` on port `8087`, includes `/healthz` `HEALTHCHECK`.
- `assistant/requirements.txt` — runtime Python dependencies (`fastapi`, `uvicorn`, `httpx`, `pydantic`, `python-dotenv`, `requests`).
- `assistant/docker-compose.yml` — standalone compose definition (ports `8087:8087`, persistent `assistant-outbox` volume, env pass-through).
- `assistant/.dockerignore` — excludes caches/outbox/tests when building with `assistant/` as context.

### Build & run (from repository root)

```powershell
docker build -f assistant/Dockerfile -t ofbiz-assistant .
docker run --rm -p 8087:8087 `
  -e OFBIZ_MODE=local `
  -e OFBIZ_BASE_URL=https://host.docker.internal:8443 `
  -e OFBIZ_USER=admin -e OFBIZ_PASSWORD=ofbiz `
  -e OFBIZ_VERIFY_SSL=false `
  -e SYSTEMONE_API_URL=http://host.docker.internal:9931/v1/systemone `
  ofbiz-assistant
```

### Docker Compose (standalone module)

```powershell
# From repository root (or run `docker compose up --build` from inside assistant/)
docker compose -f assistant/docker-compose.yml up --build -d
docker compose -f assistant/docker-compose.yml logs -f
docker compose -f assistant/docker-compose.yml down
```

### Networking notes (container -> host services)

- Inside a container, `localhost` refers to the container itself. Use `host.docker.internal` to reach OFBiz (`:8443`) or System One (`:9931`) running on the Docker host; `docker-compose.yml` adds `extra_hosts: host.docker.internal:host-gateway` for Linux compatibility.
- Default `OFBIZ_BASE_URL` in `docker-compose.yml` is `https://host.docker.internal:8443`. If OFBiz runs in another compose stack on a shared Docker network, set `OFBIZ_BASE_URL=http://<service-name>:8080` (and `OFBIZ_MODE` accordingly — token/execute paths default from `OFBIZ_MODE`).
- Frontend routing: `ofbiz-agent-frontend` Orders domain points to port `8087`, matching the published port (`8087:8087`). If the frontend also runs in Docker, ensure its API base URL resolves to this container (e.g., `http://ofbiz-assistant:8087` on a shared network).
- Human handoff `.eml` files persist in the named volume `assistant-outbox` (`/app/assistant/outbox`). Set `SMTP_HOST`/`SMTP_PORT`/`SMTP_USER`/`SMTP_PASSWORD` to send real emails instead.
