# OFBiz Shipment Domain Agent

FastAPI + LangGraph/Deep Agents service for the OFBiz shipment domain (outbound
shipment creation, picklists, packing, carrier routing, delivery confirmation,
inbound receipts, shipping-cost estimation, shipment closure). Generated from
`shipment_domain.md` and mirrored on the P2P blueprint in
`agents/purchaseorder/` and the accounting sibling in `agents/accounting/`
(see `GENERATION_REPORT.md`).

## Shape

```
agents/shipment/
├── server.py            FastAPI /auth /refresh /chat /healthz (PORT 8092)
├── agentworkflow.py     LangGraph auth/chat state machine + LoadBalancedAgentPool
├── agent.py             orchestrator: decide() → dispatch → verify()
├── systemonedecition.py Jev policy, RouteDecision, verify() guard-rails
├── systemoneconnect.py  Jev System One client
├── memorycompress.py    digest compression + memory tiers + ./memory/<thread>.md
├── agent_builder.py     MemoryHandles (Redis checkpointer + Qdrant store)
├── shipmentskills.py    SkillFileMiddleware (shipment skills tree)
├── subagents/           outbound, packing, delivery
├── tools/ofbiz_tools.py MCP tools (shipment + common performFind)
├── skills/              clause specification tree (see skills/README.md)
└── Dockerfile_shipment
```

## Environment

`REDIS_URL`, `QDRANT_URL` and `MCP_BASE_URL` are required at import. See
`.env.example` for the full set (`SHP_PARTIAL_SHIP_TOLERANCE`, …). The shipment
MCP server mounts at `<MCP_BASE_URL>/mcp/shipment` (plus `/mcp/common` for
`performFind`).

## Run locally

```powershell
cd agents/shipment
py -3 server.py        # PORT defaults to 8092
```

MCP server (from `ofbiz-mcp/`):

```powershell
uvicorn src.apiserver.server:app --host 127.0.0.1 --port 8000
```

## Build / run container

```bash
docker build -f agents/shipment/Dockerfile_shipment -t ofbiz-shipment-agent .
docker run -p 8092:8092 --env-file agents/shipment/.env ofbiz-shipment-agent
```

The container runs `python server.py`, exposes `:8092`, and health-checks
`/healthz`.

## Routes

`outbound`, `packing`, `delivery`, `router`. Approval (human confirmation) is
required for `create_shipment`, `mark_picked`, `mark_packed`, `mark_shipped`,
`confirm_delivery`, `close_shipment`, `archive_shipment`.

Shipment close / archive (clauses 9.1 / 9.2) is orchestrator-owned: the turn is
handled by `agent._closure_gate` / `agent._execute_closure`, which parses the
`shipmentId`, asks for confirmation first, then calls `close_shipment` /
`archive_shipment` and verifies the result. Because OFBiz has no close/archive
shipment status, both are `shipment_attribute` markers (`CLOSED=Y`,
`ARCHIVED=Y`).

Status changes use the substitution `updateShipment(statusId=…)` +
`createShipmentStatus` — `setShipmentStatus` is not an OFBiz service.

## Tests

```powershell
py -3 skills/testing/ofbiz-shipment/tests/run.py
```

`skills/testing/ofbiz-shipment/test_live_scenarios.py` is gated behind
`RUN_AGENT_EVALS=1` and needs the live Redis/Qdrant/LiteLLM/OFBiz stack.
