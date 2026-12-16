# Shipment Agent — Generation Document

## Objective

Create the shipment domain agent under `agents/shipment/`, mirroring
`agents/orders/` (O2C) and `agents/purchaseorder/` (P2P). Shipment is deployed
as its own container and follows the same folder structure and runtime shape.

## Reference

- `shipment.md` — OFBiz shipment domain file (shipments, carriers, picklists,
  packages, delivery). Contains business operations, formulas, rules
  `R-SHP-001..005`, materialized views and CRUD patterns.
- `agents/purchaseorder/` — reference P2P implementation; this document is
  modelled on `purchase_order_domain.md`.

## Shipment operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create shipment from order | `outbound` |
| 5.2 | Generate picklist | `outbound` |
| 6.1 | Pack & create packages | `packing` |
| 6.2 | Carrier selection & routing | `packing` |
| 7.1 | Record delivery confirmation | `delivery` |
| 7.2 | Process inbound receipt (`shipment_receipt`) | `delivery` |
| 8.1 | Estimate shipping cost | `delivery` |
| 9.1 | Close shipment | orchestrator |
| 9.2 | Archive shipment | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/shipment/server.py FastAPI, port 8092
│
▼
agents/shipment/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/shipment/agent.py orchestrator (Deep Agent)
│ route ∈ {outbound, packing, delivery, router}
│ verify() → R-SHP-001..005
▼
subagents/{outbound,packing,delivery}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/shipment ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:shipment`.
- **Long-term:** Qdrant collection `ofbiz_shipment_memories`, digest projected
  to `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces R-SHP-001..005 and the shipment
status transitions.

## Skills folder structure
agents/shipment/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── shipment-domain.md ← distilled from shipment.md
│
├── _shared/
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← R-SHP-001..005 + status transitions
│ ├── 03-formulas.md ← from shipment.md §2
│ ├── 04-table-map.md
│ └── 05-compliance.md
│
├── 05-outbound/ ← operation group: outbound
│ ├── 05.1-shipment-create.md
│ └── 05.2-picklist-generate.md
│
├── 06-packing/ ← operation group: packing
│ ├── 06.1-package-create.md
│ └── 06.2-carrier-route.md
│
├── 07-delivery/ ← operation group: delivery
│ ├── 07.1-delivery-confirm.md
│ ├── 07.2-inbound-receipt.md
│ └── 07.3-cost-estimate.md
│
└── 09-closure/ ← operation group: closure
├── 09.1-shipment-close.md
└── 09.2-shipment-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
shipment`, `operation_group`, `operation_type`, `primary_tables`,
`applies_rules`, `formulas`, `requires`, `provides`, `signals`, `tags`) and a
body with Purpose / Preconditions / Procedure / Postconditions / Constraints /
Evidence.

## Routing policy

| Condition | Route |
|-----------|-------|
| `wants_human` or `policy_exception` | `escalate` (super, urgent) |
| required ID missing | `clarify` with that field |
| ambiguity ≥ 0.65 | `clarify` |
| domain confidence < 0.55 | `router` |
| otherwise | the identified subagent |

`_SKILL_FOR`:

| Route | Skill file |
|-------|-----------|
| `outbound` | `skills/05-outbound/05.1-shipment-create.md` |
| `packing` | `skills/06-packing/06.1-package-create.md` |
| `delivery` | `skills/07-delivery/07.1-delivery-confirm.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_shipment`, `mark_picked`, `mark_packed`,
`mark_shipped`, `confirm_delivery`, `close_shipment`, `archive_shipment`.

## Guard-rails (business rules)

Copied verbatim from `shipment.md` §3:

| Rule | Meaning |
|------|---------|
| R-SHP-001 | `shipment_item.quantity` must exactly match reserved inventory quantities (or produce partial-shipment flag). |
| R-SHP-002 | Cannot mark `shipment.status_id = 'SHIPMENT_SHIPPED'` until every package has a tracking number. |
| R-SHP-003 | `picklist_item.quantity_picked <= picklist_item.quantity`. |
| R-SHP-004 | All `shipment_package_content` items must have same `shipment_id` as their parent package. |
| R-SHP-005 | Inbound `shipment_receipt` must reconcile against `order_item.quantity` at header level. |

State machine enforced in tools and `verify()`: `SHIPMENT_INPUT →
SHIPMENT_PICKED → SHIPMENT_PACKED → SHIPMENT_SHIPPED → SHIPMENT_DELIVERED`,
with `↘ SHIPMENT_CANCELLED`.

Additional controls:

- **No skill confirms financial settlement** — `delivery` stops at
  `SHIPMENT_DELIVERED`.
- Human confirmation (`interrupt_on` in `agent.py`) for `mark_shipped`,
  `confirm_delivery`, `cancel_shipment`.
- Segregation of duties: packing and shipping-confirmation SHOULD use different
  logins.
- All formulas from `shipment.md` §2 are computed in tools, never trusted to
  the LLM: `shipment_weight_total`, `shipment_volume_total`, `shipping_cost`,
  `expected_delivery_date`, `picklist_completion_pct`, `package_utilization`.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Shipment | `createShipment`, `createShipmentItem`, `updateShipment`, `setShipmentStatus` | shipment |
| Picklist | `createPicklist`, `createPicklistItem`, `updatePicklistItem`, `createPicklistBin` | shipment |
| Package | `createShipmentPackage`, `createShipmentPackageContent`, `updateShipmentPackage` | shipment |
| Cost | `createShipmentCostEstimate` | shipment |
| Delivery | `createDelivery`, `updateShipment` | shipment |
| Inbound receipt | `createShipmentReceipt`, `createShipmentReceiptRole` | shipment |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Shipment agent | **8092** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/shipment` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`, `SHP_PARTIAL_SHIP_TOLERANCE`.

## Deployment

```bash
docker build -f agents/shipment/Dockerfile_shipment -t ofbiz-shipment-agent .
docker run -p 8092:8092 --env-file agents/shipment/.env ofbiz-shipment-agent
Container runs python server.py, exposes :8092, health-checks /healthz.

Status / follow-ups
Runtime modules, subagents, tool groups and the full skills tree must be
generated from this document.

No shipment test suite exists yet; mirror skills/testing/ofbiz-agents/ for
unit coverage of decide(), verify() and R-SHP tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8092.