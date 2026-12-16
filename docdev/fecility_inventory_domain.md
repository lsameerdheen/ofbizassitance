# Facility & Inventory Agent — Generation Document

## Objective

Create the facility_inventory domain agent under `agents/facility_inventory/`,
mirroring `agents/orders/` and `agents/purchaseorder/`. Own container, same
folder structure and runtime shape.

## Reference

- `facility_inventory.md` — **table catalogue only** (facilities, warehouses,
  inventory items, lots, containers, locations). It does **not** carry a
  business-operations, state-machine, formula or rules section. Guard-rails
  must be derived from OFBiz entity/status semantics and marked `TODO-REVIEW`
  where no attached file supports them.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Facility & Inventory operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create facility / warehouse / location | `facility` |
| 5.2 | Manage facility contact & calendar | `facility` |
| 6.1 | Record inventory item (lot / serial / container) | `stock` |
| 6.2 | Inventory transfer | `stock` |
| 7.1 | Physical inventory / variance | `stocktake` |
| 7.2 | Inventory item status / temp reservation | `stocktake` |
| 8.1 | Close facility audit | orchestrator |
| 8.2 | Archive facility records | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/facility_inventory/server.py FastAPI, port 8093
│
▼
agents/facility_inventory/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/facility_inventory/agent.py orchestrator (Deep Agent)
│ route ∈ {facility, stock, stocktake, router}
│ verify() → R-FAC structural checks
▼
subagents/{facility,stock,stocktake}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/inventory ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key
  `user:<user_id>:facility_inventory`.
- **Long-term:** Qdrant collection `ofbiz_facility_inventory_memories`, digest
  projected to `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-FAC structural checks listed
under Guard-rails.

## Skills folder structure
agents/facility_inventory/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── facility_inventory-domain.md ← distilled from facility_inventory.md
│ (table catalogue only; guard-rails
│ TODO-REVIEW)
│
├── _shared/
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← derived + TODO-REVIEW
│ ├── 03-formulas.md ← only if stated; else TODO-REVIEW
│ ├── 04-table-map.md
│ └── 05-compliance.md
│
├── 05-facility/
│ ├── 05.1-facility-create.md
│ └── 05.2-facility-contact.md
│
├── 06-stock/
│ ├── 06.1-inventory-item-create.md
│ └── 06.2-inventory-transfer.md
│
├── 07-stocktake/
│ ├── 07.1-physical-inventory.md
│ └── 07.2-inventory-status.md
│
└── 08-closure/
├── 08.1-facility-audit-close.md
└── 08.2-facility-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
facility_inventory`, `operation_group`, `operation_type`, `primary_tables`,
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
| `facility` | `skills/05-facility/05.1-facility-create.md` |
| `stock` | `skills/06-stock/06.1-inventory-item-create.md` |
| `stocktake` | `skills/07-stocktake/07.1-physical-inventory.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_facility`, `create_inventory_item`,
`create_inventory_transfer`, `create_physical_inventory`,
`create_inventory_item_variance`, `close_facility_audit`, `archive_facility`.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `facility_inventory.md`.
Derive only the following structural invariants from OFBiz entity constraints,
and mark each `TODO-REVIEW` in `_shared/02-guard-rails.md` until a domain expert
signs off:

| Rule | Meaning | Source |
|------|---------|--------|
| R-FAC-001 | `inventory_item.quantity_on_hand` must be ≥ 0 after any `inventory_item_detail` post. | `TODO-REVIEW` (OFBiz semantics) |
| R-FAC-002 | `inventory_transfer` must have distinct `facility_id` (from/to). | `TODO-REVIEW` |
| R-FAC-003 | `inventory_item_detail` `quantity_on_hand_diff` must reconcile with the parent item. | `TODO-REVIEW` |
| R-FAC-004 | `inventory_item_status` cannot return to a terminal status (`INV_STTS_*` terminal). | `TODO-REVIEW` |
| R-FAC-005 | `physical_inventory` must close before `inventory_item_variance` is applied. | `TODO-REVIEW` |
| R-FAC-IMM | Records in `*_ARCHIVED` states are read-only except via reversal. | common |
| R-FAC-000 | All writes require `approval_required=true`. | common |

Additional controls:

- Human confirmation (`interrupt_on` in `agent.py`) for
  `create_inventory_transfer`, `create_physical_inventory`,
  `create_inventory_item_variance`, `archive_facility`.
- Segregation of duties: stocktake entry and variance approval SHOULD use
  different logins.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Facility | `createFacility`, `createFacilityLocation`, `createFacilityContactMech`, `createFacilityCalendar` | inventory |
| Stock | `createInventoryItem`, `createInventoryItemDetail`, `createInventoryItemStatus`, `createInventoryTransfer`, `createInventoryItemTempRes` | inventory |
| Stocktake | `createPhysicalInventory`, `createInventoryItemVariance` | inventory |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Facility & Inventory agent | **8093** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/inventory` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`, `INV_STOCK_TOLERANCE`.

## Deployment

```bash
docker build -f agents/facility_inventory/Dockerfile_facility_inventory -t ofbiz-facility-inventory-agent .
docker run -p 8093:8093 --env-file agents/facility_inventory/.env ofbiz-facility-inventory-agent
Container runs python server.py, exposes :8093, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/facility_inventory-domain.md from facility_inventory.md +
OFBiz service definitions, and mark every invented rule TODO-REVIEW.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-FAC tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8093.