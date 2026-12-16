# OFBiz Accounting Domain Agent

FastAPI + LangGraph/Deep Agents service for the OFBiz accounting domain
(invoices, payments, general ledger, financial accounts, budgets, fixed assets,
period closure). Generated from `accounting_domain.md` and mirrored on the P2P
blueprint in `agents/purchaseorder/` (see `GENERATION_REPORT.md`).

## Shape

```
agents/accounting/
├── server.py            FastAPI /auth /refresh /chat /healthz (PORT 8091)
├── agentworkflow.py     LangGraph auth/chat state machine + LoadBalancedAgentPool
├── agent.py             orchestrator: decide() → dispatch → verify()
├── systemonedecition.py Jev policy, RouteDecision, verify() guard-rails
├── systemoneconnect.py  Jev System One client
├── memorycompress.py    digest compression + memory tiers + ./memory/<thread>.md
├── agent_builder.py     MemoryHandles (Redis checkpointer + Qdrant store)
├── accountingskills.py  SkillFileMiddleware (accounting skills tree)
├── subagents/           invoicing, payments, ledger, budgeting, assets
├── tools/ofbiz_tools.py MCP tools (accounting + common performFind)
├── skills/              clause specification tree (see skills/README.md)
└── Dockerfile_accounting
```

## Environment

`REDIS_URL`, `QDRANT_URL` and `MCP_BASE_URL` are required at import. See
`.env.example` for the full set (`ACCT_PAYMENT_TOLERANCE`,
`ACCT_PRICE_TOLERANCE`, …). The accounting MCP server mounts at
`<MCP_BASE_URL>/mcp/accounting` (plus `/mcp/common` for `performFind`).

## Run locally

```powershell
cd agents/accounting
py -3 server.py        # PORT defaults to 8091
```

MCP server (from `ofbiz-mcp/`):

```powershell
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000
```

## Build / run container

```bash
docker build -f agents/accounting/Dockerfile_accounting -t ofbiz-accounting-agent .
docker run -p 8091:8091 --env-file agents/accounting/.env ofbiz-accounting-agent
```

The container runs `python server.py`, exposes `:8091`, and health-checks
`/healthz`.

## Routes

`invoicing`, `payments`, `ledger`, `budgeting`, `assets`, `router`. Approval
(human confirmation) is required for `apply_payment`, `settle_payment`,
`void_invoice`, `post_gl_transaction`, `close_period`, `archive_period`.

Period close / archive (clauses 10.1 / 10.2) is orchestrator-owned: the turn is
handled by `agent._closure_gate` / `agent._execute_closure`, which parses the
`customTimePeriodId`, asks for confirmation first, then calls `close_period` /
`archive_period` and verifies the result.

## Tests

```powershell
py -3 -m pytest skills/testing/ofbiz-accounting -q
```

`skills/testing/ofbiz-accounting/test_live_scenarios.py` is gated behind
`RUN_AGENT_EVALS=1` and needs the live Redis/Qdrant/LiteLLM/OFBiz stack.
