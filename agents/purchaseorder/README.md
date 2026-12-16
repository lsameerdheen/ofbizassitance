# OFBiz Procure-to-Pay (P2P) Domain Agent

Sibling of `agents/orders` (O2C). Same runtime shape — FastAPI surface,
load-balanced worker pool, Redis short-term checkpointer, Qdrant long-term
store, Deep Agents subagents, and an OFBiz MCP tool layer — but scoped to the
**procure-to-pay** lifecycle.

```
ofbiz-agent-frontend ─► agents/purchaseorder (FastAPI + LangGraph/Deep Agents)
                              │
                              ├─ tools/ofbiz_tools.py ─► ofbiz-mcp ─► OFBiz ERP
                              └─ skills/ (P2P clause specification)
```

## Lifecycle covered

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 / 5.2 | Create / approve purchase requisition | `requisition` |
| 6.1 – 6.4 | Convert requisition → PO, create / amend / cancel PO | `purchasing` |
| 7.1 / 7.2 | Goods receipt (GR) / return to vendor (RTV) | `receiving` |
| 8.1 – 8.3 | Vendor invoice, 3-way match, debit memo | `payables` |
| 9.1 / 9.2 | Close / archive PO | orchestrator |

## Layout

```
agents/purchaseorder/
├── server.py                # FastAPI: /auth /refresh /chat /healthz
├── agentworkflow.py         # auth/chat LangGraph + load-balanced agent pool
├── agent.py                 # orchestrator: route → subagent packet → verify
├── config.py                # env-driven settings
├── systemoneconnect.py      # Jev client
├── systemonedecition.py     # P2P routing policy, RouteDecision, verify()
├── memorycompress.py        # digest compression + memory tiers
├── purchaseskills.py        # PurchaseSkillMiddleware (skill loader)
├── agent_builder.py         # Redis checkpointer + Qdrant store
├── subagents/               # requisition, purchasing, receiving, payables
├── tools/ofbiz_tools.py     # P2P tool groups over the OFBiz MCP server
├── skills/                  # P2P clause specification
│   ├── SKILL.md
│   ├── README.md
│   ├── MANIFEST.yaml
│   ├── assets/p2p-domain.md
│   ├── _shared/             # 00-overview … 05-compliance
│   ├── 05-requisition/
│   ├── 06-purchase-order/
│   ├── 07-receiving/
│   ├── 08-payables/
│   └── 09-closure/
├── Dockerfile_purchaseorder
└── .env.example
```

## Running

```powershell
# from agents/purchaseorder
py -3 server.py                 # PORT defaults to 8090
```

The OFBiz MCP server must be reachable; set `MCP_BASE_URL`
(default `http://localhost:8000`, tools are mounted at `/mcp/<domain>`).
Set `REDIS_URL` and `QDRANT_URL` — `config.py` raises at import without them.

## Ports

| Component | Default |
|-----------|---------|
| This agent | **8090** (`PORT`) |
| O2C agent | 8089 |
| OFBiz MCP server | 8000 (`/mcp/<domain>`) |
| Frontend dev | 5173 |

Always set `MCP_BASE_URL` explicitly end-to-end; the O2C tool module
historically defaulted to `:8088`.

## API

| Route | Purpose |
|-------|---------|
| `POST /auth` | Exchange the OFBiz basic token for access/refresh tokens |
| `POST /refresh` | Refresh an expired access token |
| `POST /chat` | Run one P2P turn through the orchestrator pool |
| `GET /healthz` | Liveness probe |

`/chat` body: `{ "user_id": "...", "message": "...", "session_id": null }`
with `ofbiztoken` / `refreshtoken` headers. Thread key is
`user:<user_id>:p2p`.

## Guard-rails (R-P2P)

See `skills/_shared/02-guard-rails.md`. Summary:

| Rule | Meaning |
|------|---------|
| R-P2P-001 | Requisition / PO line quantity > 0 |
| R-P2P-002 | Requisition must be `REQ_APPROVED` before conversion |
| R-P2P-003 | No amendment once a PO is completed/cancelled |
| R-P2P-004 | No PO/line cancellation once goods are received |
| R-P2P-005 | Receipts ≤ ordered × (1 + over-receipt tolerance) |
| R-P2P-006 | RTV quantity ≤ received quantity |
| R-P2P-007 | Invoice amount > 0 and price within tolerance (else approval) |
| R-P2P-008 | Invoiced quantity ≤ received quantity |
| R-P2P-009 | PO carries `SUPPLIER` + `BILL_FROM_VENDOR` roles |
| R-P2P-010 | Debit memo > 0, ≤ original invoice, with a reason |
| R-P2P-011 | Only completed POs may be archived |

## Human approval

`agent.py` sets `interrupt_on` for `cancel_po`, `receive_goods` and
`issue_debit_memo`. Requisition approval and out-of-tolerance invoices require
human confirmation (`approval_required`). No skill releases a payment; the
furthest state is `INVOICE_READY`.

## Tests

There is no P2P test suite yet. The O2C agent suite lives at
`skills/testing/ofbiz-agents/` and can be mirrored for this domain.
