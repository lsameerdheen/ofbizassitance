# Facility & Inventory Domain Agent — Generation Report

Source document: `docdev/fecility_inventory_domain.md` (authoritative, **table
catalogue only** — no business rules, state machine or formulas)
Reference table catalogue: `ofbiz-knowledge/domains/facility_inventory.md`
Blueprint: `agents/purchaseorder/` (P2P) for the tree; `agents/accounting/` for
the completed report/test shape
Generated: 2026-12-11 (finalised 2026-12-12)
Port: **8093**

---

## 1. Reconciliation note (Phase A)

| Doc requirement | Implementation | Match |
|-----------------|----------------|-------|
| Port 8093, `/auth` `/refresh` `/chat` `/healthz` | `server.py`, `config.py` (`PORT` default 8093) | ✅ |
| `LoadBalancedAgentPool` + LangGraph auth/chat machine | `agentworkflow.py` (`AGENT_POOL_SIZE`) | ✅ |
| Routes: facility, stock, stocktake, router | `systemonedecition.py` `_SKILL_FOR` | ✅ |
| 3 subagents + orchestrator-owned 8.1 / 8.2 | `agent.py` + `subagents/` + `CLOSURE_TOOLS` | ✅ |
| `decide()` / `verify()` separation | `systemonedecition.py` | ✅ |
| Skills tree exactly as documented | `skills/` (see §2) | ✅ |
| Thread key `user:<user_id>:facility_inventory` | `agentworkflow.py` | ✅ |
| Qdrant collection `ofbiz_facility_inventory_memories` | `config.py`, `.env.example` | ✅ |
| `interrupt_on`: `create_inventory_transfer`, `create_physical_inventory`, `create_inventory_item_variance`, `archive_facility` | `agent.py` | ✅ |
| `approval_required`: `create_facility`, `create_inventory_item`, `create_inventory_transfer`, `create_physical_inventory`, `create_inventory_item_variance`, `close_facility_audit`, `archive_facility` | `systemonedecition.py` `_APPROVAL_TOOLS` / `_APPROVAL_ACTIONS` | ✅ |
| MCP mount `/mcp/inventory` + `/mcp/common` | `tools/ofbiz_tools.py`, `config.py` | ✅ |
| `INV_STOCK_TOLERANCE` | `.env.example`, tools, `systemonedecition.py` | ✅ |
| Guard-rails R-FAC-001 … R-FAC-005, R-FAC-IMM, R-FAC-000 | `skills/_shared/02-guard-rails.md`, tools, `verify()` | ✅ (all TODO-REVIEW) |
| No invented state machine | closure via attribute markers; item statuses marked TODO-REVIEW | ✅ |

### TODO-REVIEW list

The source document is a table catalogue only. Every business rule and the item
status catalogue are derived from OFBiz entity semantics and marked
`TODO-REVIEW` in `skills/_shared/02-guard-rails.md`:

- **R-FAC-001** — `quantity_on_hand` must be ≥ 0 after any `inventory_item_detail`
  post.
- **R-FAC-002** — `inventory_transfer` must have distinct from/to facilities.
- **R-FAC-003** — `inventory_item_detail.quantity_on_hand_diff` must reconcile
  with the parent item.
- **R-FAC-004** — `inventory_item_status` cannot leave a terminal status; the
  terminal `INV_STTS_*` set (`INV_TERMINAL_STATUSES`) must be confirmed.
- **R-FAC-005** — a variance must reference a closed `physical_inventory`.
- **R-FAC-IMM** — an archived facility is read-only.
- **R-FAC-000** — all writes require `approval_required=true`.
- No formula is stated by the document; only guard-rail arithmetic (H-1…H-3) is
  defined.

`_SKILL_FOR`, the routes and the approval/interrupt sets are copied verbatim
from `docdev/fecility_inventory_domain.md` (§Routes / §Guard-rails); the tool
names in that document are mirrored by the routing verbs in
`systemonedecition._ACTION_TO_TOOL`.

---

## 2. Files generated

```
agents/facility_inventory/
├── .env.example                        PORT=8093, INV_STOCK_TOLERANCE, INV_TERMINAL_STATUSES
├── Dockerfile_facility_inventory       python server.py, EXPOSE 8093, /healthz check
├── README.md
├── GENERATION_REPORT.md                ← this file
├── config.py
├── server.py
├── agentworkflow.py
├── agent_builder.py
├── memorycompress.py                   facility / item / transfer / physical-inventory IDs
├── systemoneconnect.py
├── systemonedecition.py                decide() / verify() / closure_plan()
├── facilityinventoryskills.py          FacilityInventorySkillMiddleware
├── agent.py                            orchestrator + closure gate/tools
├── subagents/
│   ├── __init__.py
│   ├── _factory.py                     SUPER/SIMPLE models + skill middleware
│   ├── _common.py                      per-subagent prompts + JSON contract
│   ├── facility_agent.py
│   ├── stock_agent.py
│   └── stocktake_agent.py
├── tools/
│   ├── __init__.py
│   └── ofbiz_tools.py                  facility / stock / stocktake / closure tools
└── skills/
    ├── SKILL.md, README.md, MANIFEST.yaml
    ├── assets/facility_inventory-domain.md
    ├── _shared/00-overview … 05-compliance
    ├── 05-facility/05.1-facility-create.md, 05.2-facility-contact.md
    ├── 06-stock/06.1-inventory-item-create.md, 06.2-inventory-transfer.md
    ├── 07-stocktake/07.1-physical-inventory.md, 07.2-inventory-status.md
    └── 08-closure/08.1-facility-audit-close.md, 08.2-facility-archive.md

skills/testing/ofbiz-facility_inventory/
├── SKILL.md
├── run.ps1 / run.sh
└── tests/
    ├── conftest.py, support.py, run.py, __init__.py
    ├── test_routing.py
    ├── test_verify.py
    ├── test_skills.py
    ├── test_memory.py
    ├── test_tools.py
    ├── test_scenarios.py
    └── test_live_scenarios.py          gated: RUN_AGENT_EVALS=1
```

---

## 3. Service verification

Every service string the tools call targets the MCP `/mcp/inventory` mount (plus
`performFind` on `/mcp/common`). Verified against
`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/inventory.py`:

`createFacility`, `createFacilityLocation`, `createFacilityContactMech`,
`createFacilityContactMechPurpose`, `createFacilityAttribute`,
`createInventoryItem`, `createInventoryItemDetail`, `createInventoryItemStatus`,
`createInventoryTransfer`, `createInventoryItemTempRes`,
`createPhysicalInventory`, `createInventoryItemVariance`, `updateFacility`,
`updateInventoryItem`, `performFind`.

### Service substitutions (documented in `skills/assets/facility_inventory-domain.md`)

| Documented | Finding | Resolution |
|------------|---------|------------|
| `createFacilityCalendar` | **not exposed** by the generated inventory MCP module | Calendar entries are `createFacilityAttribute(FACILITY_CALENDAR_<TYPE>)` markers (`TODO-REVIEW`). |
| Close facility audit (Clause 8.1) | No OFBiz close/audit service | `createFacilityAttribute(AUDIT_CLOSED=Y)`; `is_closed` derived from the attribute. |
| Archive facility (Clause 8.2) | No OFBiz archive service | `createFacilityAttribute(ARCHIVED=Y)`; `is_archived` derived from the attribute. |
| `setInventoryItemStatus` | Not an OFBiz service | `updateInventoryItem(statusId=…)` + `createInventoryItemStatus` history row. |
| `quantity_on_hand` | OFBiz exposes `InventoryItem.quantityOnHandTotal` | Tools read `quantityOnHandTotal`; replies use `quantity_on_hand_total`. |
| `physical_inventory` facility | No facility column in the table catalogue | The facility is echoed on the tool reply and repeated on each variance (`TODO-REVIEW`). |

---

## 4. Deviations from the blueprint / doc

| # | Deviation | Reason |
|---|-----------|--------|
| D-1 | `interrupt_on` = `create_inventory_transfer`, `create_physical_inventory`, `create_inventory_item_variance`, `archive_facility`; `approval_required` = {`create_facility`, `create_inventory_item`, `create_inventory_transfer`, `create_physical_inventory`, `create_inventory_item_variance`, `close_facility_audit`, `archive_facility`} (`_APPROVAL_TOOLS`, mirrored by the routing verbs in `_APPROVAL_ACTIONS`). | The domain document names those tools verbatim; the routing verbs are the Jev `action_verb` vocabulary that dispatches to them. |
| D-2 | Facility closure uses `facility_attribute` markers (`AUDIT_CLOSED=Y`, `ARCHIVED=Y`) and no facility status machine is invented. | The document defines no facility status machine and no close/archive service; inventing statuses would violate "do not fabricate". |
| D-3 | Inventory item terminal statuses (`INV_TERMINAL_STATUSES`) are configuration with a `TODO-REVIEW` default set. | No status catalogue is attached to the document; the standard `INV_STTS_*` set is used and flagged for review. |
| D-4 | `create_facility_calendar` stores attribute markers instead of calling `createFacilityCalendar`. | The service is absent from the generated inventory MCP module. |
| D-5 | `tools/ofbiz_tools.py` does **not** connect to MCP at import; each tool opens a short-lived `fastmcp.Client`. | Avoids blocking import and keeps the module importable in tests. |
| D-6 | `memorycompress.py` is rebranded to facility / item / transfer / physical-inventory IDs (`FAC|FACILITY`, `LOC|BIN`, `INV|ITEM`, `XFER|TRF`, `PHYINV|PHY|PI`). | The blueprint's P2P and shipment prefixes do not occur in this domain. |
| D-7 | Clauses 8.1 / 8.2 are executed by an orchestrator-owned path (`closure_plan` → `_closure_short_circuit` → dispatch with the closure skill), parsing the `facilityId` and requiring an explicit confirmation. | The document assigns closure to the orchestrator and no subagent owns closure tools. |
| D-8 | `verify()` is a **structural** reply verifier over R-FAC-001 … R-FAC-005 and Clauses 8.1 / 8.2; the hard guard-rails live in the tool layer. | Matches the P2P/accounting pattern — the tool owns the database row. |
| D-9 | `get_facility` / `get_inventory_item` are read-only tools added beyond the verb list so the subagents can resolve IDs before a write. | The document lists `performFind` for lookup; these tools wrap the common entity reads. |

Files outside `agents/facility_inventory/`: the test skill
(`skills/testing/ofbiz-facility_inventory/`) and the frontend domain switch
(§7). `agents/orders/` and `agents/purchaseorder/` are untouched.

---

## 5. Guard-rail coverage

| Rule | Enforced in tools | Enforced in `verify()` | Test written |
|------|-------------------|------------------------|--------------|
| R-FAC-001 no negative on-hand | `create_inventory_item_detail`, `create_inventory_item_variance`, `create_inventory_transfer` | `inventory_item`, `inventory_item_detail` | ✅ |
| R-FAC-002 distinct transfer facilities | `create_inventory_transfer` | `inventory_transfer` | ✅ |
| R-FAC-003 detail diff reconciles | `create_inventory_item_detail` | `inventory_item_detail` | ✅ |
| R-FAC-004 no exit from terminal status | `create_inventory_item_status`, `create_inventory_item` | `inventory_item_status` | ✅ |
| R-FAC-005 variance needs physical inventory | `create_inventory_item_variance` | `inventory_item_variance` | ✅ |
| R-FAC-IMM archived is read-only | `_require_mutable_facility` | `facility` / `facility_archive` | ✅ |
| R-FAC-000 writes need approval | `systemonedecition._APPROVAL_TOOLS` / `_APPROVAL_ACTIONS` (consumed by `agent.py`) | — | ✅ |
| Clause 8.1 audit close | `close_facility_audit` | `facility_close` | ✅ |
| Clause 8.2 archive requires closed audit | `archive_facility` | `facility_archive` | ✅ |

Route tables, the approval set and `_SKILL_FOR` / `_CLOSURE_SKILL` paths are
covered by `test_routing.py` / `test_skills.py` / `test_tools.py`.

---

## 6. Test result

The suite was **created but not executed** in this session (per the run
instruction for generation). Command to run:

```
py -3 -m pytest skills/testing/ofbiz-facility_inventory -q
```

`test_live_scenarios.py` skips at collection unless `RUN_AGENT_EVALS=1` and the
live Redis/Qdrant/LiteLLM/OFBiz stack is up (ToolCorrectness ≥ 0.9,
TaskCompletion ≥ 0.85). Offline scenarios use deterministic metrics — no judge
model, no network.

---

## 7. Frontend switch

Location: `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx`. Added
`facility_inventory: { label: 'Facility & Inventory', port: 8093 }` to
`AGENT_DOMAINS` so `urlsForDomain` rewrites `/auth`, `/refresh`, `/chat` to
`:8093`, and `QUICK_PROMPTS_BY_DOMAIN.facility_inventory` presets **Create
Facility**, **Transfer Stock**, **Physical Inventory**, **Close Facility
Audit**. `:8089` (O2C) stays the default. `config.test.js` was extended to
assert the new domain entry and prompts.

---

## 8. Open items

1. Run the offline suite once
   (`py -3 -m pytest skills/testing/ofbiz-facility_inventory`) and record the
   pass/skip counts here.
2. Live DeepEval run once the stack is up (`RUN_AGENT_EVALS=1`).
3. Confirm the `INV_TERMINAL_STATUSES` set and the R-FAC-001 … R-FAC-005
   semantics with OFBiz ops (all `TODO-REVIEW`).
4. Generate `createFacilityCalendar` in the inventory MCP module; replace the
   `FACILITY_CALENDAR_*` attribute substitution.
