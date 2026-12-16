# AGENTS.md

OFBiz Order-to-Cash assistant. Three apps in one tree:

`ofbiz-agent-frontend` (React chat UI) → `agents/orders` (FastAPI + LangGraph/Deep Agents) → `ofbiz-mcp` (FastMCP tools) → OFBiz ERP.

## Repo map

- `agents/orders/` — agent backend.
  - `server.py` — FastAPI `/auth`, `/refresh`, `/chat`, `/healthz`; runs on port `PORT` (default 8089). CORS allows `localhost:5173`.
  - `agentworkflow.py` — LangGraph auth/chat state machine plus a 4-worker agent pool; the path `server.py` uses.
  - `agent.py` — `build_orchestrator`, `orchestrate`, `orchestrate_async`; imported by tests and `agentworkflow`.
  - `agent_builder.py` — `MemoryHandles` (Redis checkpointer + Qdrant store).
  - `systemonedecition.py` — Jev routing policy and `verify` guard-rails. `memorycompress.py` — digest compression + memory tiers.
  - `skills/SKILL.md` + `references/` — the O2C clause spec loaded by `OrdersSkillMiddleware`.
- `ofbiz-mcp/src/apiserver/` — FastMCP server.
  - `server.py` — builds the ASGI `app`, mounts one FastMCP app per domain at `/mcp/<domain>`, health at `/health`.
  - `ofbiz_mcp/client.py` — OFBiz token login + `executeAnyOfbizService` dispatcher.
  - `ofbiz_mcp/tools/` — **generated** (13 domain modules). `generate_tools.py` regenerates them.
- `ofbiz-agent-frontend/` — Vite + React 19 UI. `src/ofbiz_agent_chat.tsx` is the whole app (login gateway, sessions, chat, mock mode, payload inspector).
- `skills/testing/` — the only test suites (see below).

## Commands

- Python is `py -3` (plain `python` is not on PATH). Local interpreters: 3.13 and 3.11; Docker pins 3.12.
- Agents tests: `py -3 skills/testing/ofbiz-agents/tests/run.py`
- MCP tests: `py -3 skills/testing/ofbiz-mcp/tests/run.py`
- Frontend tests: `cd ofbiz-agent-frontend && npm install && npm test` (Vitest; Node >= 22.22 required).
- Agent API: `cd agents/orders && py -3 server.py`
- MCP server (from `ofbiz-mcp/`): `uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000`
- Frontend dev: `cd ofbiz-agent-frontend && npm run dev`

There is no pytest runner and no root test discovery. Each test skill owns its
own `run.py`/runner; see `skills/testing/*/SKILL.md`.

## Environment

- `agents/orders/config.py` indexes `REDIS_URL` and `QDRANT_URL` at import and
  raises `KeyError` if either is missing. It also reads `AGENT_MODEL` (default
  `anthropic:claude-sonnet-5`), `OFBIZ_BASE_URL`, `OFBIZ_API_KEY`,
  `MEMORY_FILE`, `SKILLS_DIR`.
- Runtime memory is Redis (short-term checkpointer) + Qdrant (long-term store).
  There is no Postgres/pgvector path in `agent_builder.py`; the Postgres helpers
  in `memorycompress.py` are optional/inert.
- `memorycompress` also writes a human-readable projection to
  `./memory/<thread_id>.md` (`OFBIZ_MEMORY_DIR` to relocate).
- MCP server config is separate from the agent config: `OFBIZ_BASE_URL` plus
  `OFBIZ_USERNAME`/`OFBIZ_PASSWORD` or `OFBIZ_TOKEN`; `MCP_HOST`/`MCP_PORT`/
  `MCP_PATH`; `OFBIZ_MCP_MODULES`/`OFBIZ_MCP_TOOLS` narrow the loaded tools.
- Repo is not a git repository; treat all edits as uncommitted.

## Import-time and runtime gotchas

- `agents/orders/tools/ofbiz_tools.py` runs `asyncio.run(_startupmcp())` at
  import and connects to `MCP_SERVER_URL` (default
  `http://localhost:8088/mcp` — stale versus the server's default port 8000 and
  `/mcp/<domain>` mounts). Its module-level `LANGCHAIN_CLIENT_OFBIZ_TOOLS` is
  annotated `Any` even though the startup code rebinds it locally.
- `agents/orders/server.py` calls `asyncio.run(_startup())` at import time, so
  importing the module starts the 4-worker pool. Never import it from tests.
- `ofbiz-mcp/src/apiserver/__init__.py` calls `loadModuleBasedTools()` on package
  import, registering all domains; `server.py` then calls `load_tools(...)` again
  per domain. `server.py`'s `__main__` block is commented out and it uses
  relative imports, so `python server.py` does not serve anything — use uvicorn.
- Never run `generate_tools.main()` in tests: it deletes and rewrites every
  `ofbiz_mcp/tools/*.py`. Only its pure helpers (`module_for`, `tool_name`,
  `python_name`, `render_tool`) are unit-tested.
- `OFBizClient.execute` retries exactly once on HTTP 401 after a fresh login.
  Timeouts/transport failures are never retried (the service may have run).
  A 200 response with `responseMessage: error|fail` is still raised as a tool error.
- `config.py` and the frontend's `DEFAULT_CONFIG` disagree on ports: the UI talks
  to `:8089`, the MCP server defaults to `:8000`, and `ofbiz_tools.py` defaults
  to `:8088`. Set `MCP_SERVER_URL` explicitly when running end-to-end.

## Frontend test quirks

- Specs live in `ofbiz-agent-frontend/src/__tests__/` (Vite resolves bare imports
  from the importer's directory). The skill wrapper is
  `skills/testing/ofbiz-frontend/run.ps1`.
- `src/test-setup.js` polyfills `Element.prototype.scrollIntoView`; jsdom has no
  speech APIs, so TTS paths early-return.
- Chat starts in live mode (`useMock: false`). Tests flip "Use Interactive Mock
  Mode" on the pre-login API Config modal. Mock login waits 500 ms; mock replies
  wait 1200 ms.
- The send button is icon-only; use `composerSendButton()` from
  `src/__tests__/helpers.jsx`.

## Testing conventions

- Python: stdlib `unittest` only. Agents tests stub `tools.ofbiz_tools` before
  importing `agent` (see `skills/testing/ofbiz-agents/tests/support.py`). MCP
  tests use `httpx.MockTransport` and a minimal `fastmcp` shim when FastMCP is
  not installed.
- Frontend: Vitest + Testing Library + jest-dom + user-event + jsdom.
- Every `SKILL.md` must start with YAML frontmatter (`name`, `description`).
- `agents/orders/eval/orders_test.py` is an opt-in live DeepEval runner, not part
  of any suite. It exits unless `RUN_AGENT_EVALS=1`, needs the live stack, and
  keeps ToolCorrectness >= 0.9, TaskCompletion >= 0.85. `eval/smoke.py` is a
  manual live smoke script, also not wired into a runner.
- `ofbiz-mcp/src/apiserver/tests/test_server.py` is a legacy manual E2E script
  for an older flat server layout; it is not a suite and does not run as-is.
