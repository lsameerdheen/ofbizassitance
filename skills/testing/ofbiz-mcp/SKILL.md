---
name: test-ofbiz-mcp
description: >
  Offline unit suite for ofbiz-mcp: the OFBiz REST client and the tool
  generator/registry. Use when changing client.py, generate_tools.py, app.py,
  server.py, or the generated tools. unittest + httpx.MockTransport; no OFBiz
  server or FastMCP install required.
---

# OFBiz MCP test skill

## Run

From the repository root:

```powershell
py -3 skills/testing/ofbiz-mcp/tests/run.py
```

Single module:

```powershell
py -3 -m unittest discover -s skills/testing/ofbiz-mcp/tests -p "test_client.py" -v
```

## What is covered

| File | Subject |
| --- | --- |
| `test_client.py` | `OFBizClient` HTTP contract via `httpx.MockTransport`: static token, login + caching, one 401 retry, error bodies, non-JSON responses, transport failures; `execute_service` None-filtering and renames |
| `test_generate_tools.py` | `module_for`, `tool_name`, `python_name`, `docstring`, `render_tool` (framework/credential filtering, renames, dispatcher special case) |

## Non-obvious constraints

- `client.py` imports `ToolError` from `.app`, which imports `fastmcp`. If
  `fastmcp` is absent, `tests/support.py` installs a minimal shim so the real
  client code still loads. The shim does not test FastMCP.
- `client.py` builds a module-level `client = OFBizClient()` at import. Tests
  patch `ofbiz_mcp.client.client`; never rely on that global for network.
- Construct clients with `OFBizClient(transport=httpx.MockTransport(handler))`.
  Set env vars through `patch.dict(os.environ, ...)` *before* construction,
  because all paths, credentials and timeouts are read in `__init__`.
- Never call `generate_tools.main()` in tests. It deletes and rewrites every
  `ofbiz_mcp/tools/*.py`. Only exercise the pure helpers.
- `server.py` registers tools at import for every domain; importing it is slow
  but offline. Prefer importing `ofbiz_mcp.client` directly.
- The repo root is resolved as `parents[4]` from `tests/support.py`; changing
  the skill directory depth breaks `APISERVER`.

## Live end-to-end script

`ofbiz-mcp/src/apiserver/tests/test_server.py` is a legacy manual E2E script
(mock OFBiz + FastMCP client). It targets an older server layout and does not
run against the current per-domain mounts; do not treat it as part of this
suite. `AGENTS.md` describes it as a manual live script, not a test runner.

## Adding a test

Add `test_*.py` under `tests/`, call `support.ensure_runtime()` before importing
`ofbiz_mcp.*` or `generate_tools`, and script responses with `RecordingHandler`
in `test_client.py`. No pytest, no new dependencies.
