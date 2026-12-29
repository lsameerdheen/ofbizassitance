# OFBiz MCP server

Full documentation: [`src/apiserver/README.md`](src/apiserver/README.md).

One `@mcp.tool` per OFBiz service, grouped into 13 domain modules. Each domain is
served separately from `src/apiserver/server.py`.

## Install

```bash
cd ofbiz-mcp
python -m venv .venv && source .venv/bin/activate
pip install -r src/apiserver/requirements.txt
```

## Run

`server.py` uses package-relative imports and its `__main__` block is disabled,
so start it through an ASGI server:

```bash
cd ofbiz-mcp
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000
```

- Health: `GET http://127.0.0.1:8000/health`
- Domains: `http://127.0.0.1:8000/mcp/<domain>` (e.g. `/mcp/order`)

Connection mode is controlled by `OFBIZ_MODE`:

- `local` (default): retains the existing `https://localhost:8443` defaults.
- `remote`: requires `OFBIZ_BASE_URL` (fails fast at startup if missing) and
  reads credentials from `OFBIZ_USER` (or `OFBIZ_USERNAME`) / `OFBIZ_PASSWORD`,
  or `OFBIZ_TOKEN`. Remote mode defaults `OFBIZ_TOKEN_PATH` to
  `/rest/auth/api/token`.

See `src/apiserver/.env.example` for every variable.

## Regenerate tools

```bash
python src/apiserver/generate_tools.py src/apiserver/serviceslist.json
```

This deletes and rewrites every file in `src/apiserver/ofbiz_mcp/tools/`. Never
edit generated tool modules by hand.

## Test

```bash
py -3 ../skills/testing/ofbiz-mcp/tests/run.py
```

stdlib `unittest` only; the suite uses `httpx.MockTransport` and needs no OFBiz
server. See `skills/testing/ofbiz-mcp/SKILL.md`.
