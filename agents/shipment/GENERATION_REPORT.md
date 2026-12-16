# Shipment Domain Agent — Generation Report

Source document: `docdev/shipment_domain.md` (authoritative; **no**
`TODO-REVIEW` rules)
Blueprint: `agents/purchaseorder/` (P2P) for the tree; `agents/accounting/` for
the completed report/test shape
Generated: 2026-12-11
Port: **8092**

---

## 1. Reconciliation note (Phase A — approved)

| Doc requirement | Implementation | Match |
|-----------------|----------------|-------|
| Port 8092, `/auth` `/refresh` `/chat` `/healthz` | `server.py`, `config.py` (`PORT` default 8092) | ✅ |
| `LoadBalancedAgentPool` + LangGraph auth/chat machine | `agentworkflow.py` (`AGENT_POOL_SIZE`) | ✅ |
| Routes: outbound, packing, delivery, router | `systemonedecition.py` `_SKILL_FOR` | ✅ |
| 3 subagents + orchestrator-owned 9.1 / 9.2 | `agent.py` + `subagents/` + `CLOSURE_TOOLS` | ✅ |
| `decide()` / `verify()` separation | `systemonedecition.py` | ✅ |
| Skills tree exactly as documented | `skills/` (see §2) | ✅ |
| Thread key `user:<user_id>:shipment` | `agentworkflow.py` | ✅ |
| Qdrant collection `ofbiz_shipment_memories` | `config.py`, `.env.example` | ✅ |
| `interrupt_on` for shipped/delivered/cancel/close/archive | `agent.py` | ✅ (see D-1) |
| `approval_required` for create/picked/packed/shipped/delivered/close/archive | `systemonedecition.py` `_ALWAYS_APPROVAL_ACTIONS` | ✅ |
| Formulas F-1 … F-6 computed in tools | `tools/ofbiz_tools.py` | ✅ |
| MCP mount `/mcp/shipment` + `/mcp/common` | `tools/ofbiz_tools.py`, `config.py` | ✅ |
| `SHP_PARTIAL_SHIP_TOLERANCE` | `.env.example`, tools | ✅ |

`shipment_domain.md` is the authoritative document, so no rule was promoted or
demoted. **TODO-REVIEW rules: none.** Rules R-SHP-001 … R-SHP-005 are copied
verbatim; the closure clauses and state machine are normative in §4.2–§4.3.

---

## 2. Files generated

```
agents/shipment/
├── .env.example                   PORT=8092, SHP_PARTIAL_SHIP_TOLERANCE=0.0
├── Dockerfile_shipment            python server.py, EXPOSE 8092, /healthz check
├── README.md
├── GENERATION_REPORT.md           ← this file
├── config.py
├── server.py
├── agentworkflow.py
├── agent_builder.py
├── memorycompress.py
├── systemoneconnect.py
├── systemonedecition.py           decide() / verify() / closure_plan()
├── shipmentskills.py              ShipmentSkillMiddleware
├── agent.py                       orchestrator + closure gate/tools
├── subagents/
│   ├── __init__.py
│   ├── _factory.py               SUPER/SIMPLE models + skill middleware
│   ├── _common.py                per-subagent prompts + JSON contract
│   ├── outbound_agent.py
│   ├── packing_agent.py
│   └── delivery_agent.py
├── tools/
│   ├── __init__.py
│   └── ofbiz_tools.py            F-1…F-6, 17 tools, 4 tool groups
└── skills/
    ├── SKILL.md, README.md, MANIFEST.yaml
    ├── assets/shipment-domain.md
    ├── _shared/00-overview … 05-compliance
    ├── 05-outbound/05.1-shipment-create.md, 05.2-picklist-generate.md
    ├── 06-packing/06.1-package-create.md, 06.2-carrier-route.md
    ├── 07-delivery/07.1-delivery-confirm.md, 07.2-inbound-receipt.md, 07.3-cost-estimate.md
    └── 09-closure/09.1-shipment-close.md, 09.2-shipment-archive.md

skills/testing/ofbiz-shipment/
├── SKILL.md
├── run.ps1 / run.sh
└── tests/
    ├── conftest.py, support.py, run.py, __init__.py
    ├── test_routing.py
    ├── test_verify.py
    ├── test_skills.py
    ├── test_memory.py
    ├── test_tools.py              F-1…F-6, tool groups, state machines
    ├── test_scenarios.py          DeepEval (offline, deterministic metrics)
    └── test_live_scenarios.py     gated: RUN_AGENT_EVALS=1
```

---

## 3. Service verification

Every service string the tools call targets the MCP `/mcp/shipment` mount (plus
`performFind` on `/mcp/common`):

`createShipment`, `createShipmentItem`, `updateShipment`,
`createShipmentStatus`, `createPicklist`, `createPicklistBin`,
`createPicklistItem`, `updatePicklistItem`, `createShipmentPackage`,
`createShipmentPackageContent`, `createShipmentRouteSegment`,
`createDelivery`, `createShipmentReceipt`, `createShipmentReceiptRole`,
`calcShipmentCostEstimate`, `createShipmentAttribute`.

### Service substitutions (documented in `skills/assets/shipment-domain.md`)

| Documented | Finding | Resolution |
|------------|---------|------------|
| `setShipmentStatus` | **not an OFBiz service** | Every status change is `updateShipment(statusId=…)` + a `createShipmentStatus` history row (`_set_status`). |
| `createShipmentCostEstimate` | Only stores a rate row; it does not return an amount | `estimate_shipping_cost` calls `calcShipmentCostEstimate` and computes F-3 in the tool. |
| Close / archive (Clauses 9.1 / 9.2) | No OFBiz `closeShipment` / `archiveShipment` service or status | Attribute markers: `createShipmentAttribute(CLOSED=Y)` / `ARCHIVED=Y`; `is_closed` / `is_archived` are derived from the attributes. |
| `createShipmentReceiptRole` | Required for the receiver only when a party is supplied | `create_shipment_receipt` writes the receipt, then the receiver role if `party_id` is present. |
| `updateShipmentPackage` | Present, unused | Package state is advanced through the shipment status machine; there is no separate package status in the spec. |
| `findShipmentsByCriteria` / `findPackagesByCriteria` (skill notes) | Not OFBiz services | All lookups use `performFind` on `/mcp/common` (`Shipment`, `ShipmentPackage`, `ShipmentItem`, …). |

---

## 4. Deviations from the blueprint / doc

| # | Deviation | Reason |
|---|-----------|--------|
| D-1 | `close_shipment` **and** `archive_shipment` are in `interrupt_on` (plus `mark_shipped`, `confirm_delivery`, `cancel_shipment`) and in `approval_required`, although the doc body only spells out `mark_shipped`, `confirm_delivery`, `cancel_shipment` for `interrupt_on`. | The prompt §4 acceptance table (and the doc's own approval list) requires human confirmation for closure; the body sentence is an omission. `cancel_shipment` is an interrupt but not an `approval_required` action, matching the acceptance table. |
| D-2 | `_REQUIRED_IDS` requires the specific ID per action: `has_order_id` for create, `has_shipment_id` for pick/pack/ship/deliver/estimate/read/update/cancel, and the shipment ID for close/archive. | A partial match cannot execute; the P2P blueprint clarifies only when no ID is present, but shipment actions each need exactly one identifier. |
| D-3 | `tools/ofbiz_tools.py` does **not** connect to MCP at import. | Avoids blocking import and makes the module importable in tests. Tools open a short-lived `fastmcp.Client` per call. |
| D-4 | `subagents/_factory.py` keeps the literal SUPER/SIMPLE LiteLLM gateway settings from the blueprint. | Verbatim mirror; change centrally if the gateway moves. |
| D-5 | `memorycompress.py` was rebranded to shipment IDs (`SHP|SHIP`, `PICK|PKL`, `PKG|BOX`, `DLV|DEL`, `RCPT|RCV`) and shipment approval intents. | The blueprint's P2P prefixes (`REQ`, `PO`, `GRN`, `RTV`) do not occur in this domain. |
| D-6 | `agent_builder.MemoryHandles.build_store()` lazily calls `__aenter__()` when the handles are unset. | The blueprint calls `build_store()` without entering the async context, so it returns `(None, None)` and silently loses Redis + Qdrant persistence. The lazy guard keeps the blueprint's call site and satisfies the doc's §Context persistence. |
| D-7 | Clause 9.1 / 9.2 are executed by a deterministic orchestrator path (`closure_plan` → `_closure_gate` → `_execute_closure`) instead of being routed to a subagent; the shipment ID is parsed from the request and a second explicit confirmation (**"confirm"**) is required before the tool runs. `mark_shipped`, `confirm_delivery` and `cancel_shipment` remain normal subagent actions with `interrupt_on`. | The spec assigns closure to the orchestrator and no subagent owns closure tools. A deterministic path makes "close/archive is orchestrator-owned" true even when the LLM mislabels the domain, and keeps the human gate enforceable without an extra agent hop. Earlier code sent `mark_shipped` / `confirm_delivery` / `cancel_shipment` through the closure executor and would have failed; it now only handles `close` / `archive`. |
| D-8 | `close_shipment` is idempotent and rejects a non-delivered shipment; `archive_shipment` accepts `SHIPMENT_DELIVERED` or a `CLOSED=Y` marker and is idempotent. | Clauses 9.1 / 9.2 require "only when delivered/closed" and retry safety; there is no native close/archive status, so the attribute rows are the source of truth. |
| D-9 | `verify()` covers R-SHP-001 … R-SHP-005, F-4/F-5 and Clauses 9.1/9.2, but it is a **structural** reply verifier: it checks the shape of the subagent reply, not the database. | Matches the P2P/accounting pattern — hard guard-rails live in the tool layer, which has the shipment row. |

Files outside `agents/shipment/`: the test skill
(`skills/testing/ofbiz-shipment/`) and the frontend domain switch (§7:
`ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx`). `agents/orders/` and
`agents/purchaseorder/` are untouched.

---

## 5. Guard-rail coverage

| Rule | Enforced in tools | Enforced in `verify()` | Tested |
|------|-------------------|------------------------|--------|
| R-SHP-001 quantity = reserved (or partial flag) | `create_shipment` (`PARTIAL_SHIP_TOLERANCE`) | `shipment` + `partial_shipment` | ✅ |
| R-SHP-002 no SHIPPED without tracking | `mark_shipped`, `assign_carrier` | `shipment_status` SHIPPED | ✅ |
| R-SHP-003 picked ≤ ordered | `update_picklist_item`, `mark_picked` | `picklist` / `picklist_item` | ✅ |
| R-SHP-004 package content on its own shipment | `create_shipment_package_content` | `shipment_package_content` | ✅ |
| R-SHP-005 receipt reconciles at header | `create_shipment_receipt` | `shipment_receipt` | ✅ |
| State machine (§4.2) | `_assert_transition` | status whitelist | ✅ |
| No financial settlement | delivery tools | `shipment_delivery` | ✅ |
| Clause 9.1 close requires DELIVERED | `close_shipment` | `shipment_close` | ✅ |
| Clause 9.2 archive requires closed/delivered | `archive_shipment` | `shipment_archive` | ✅ |

State machine tables, the approval set and `_SKILL_FOR` / `_CLOSURE_SKILL`
paths are covered by `test_routing.py` / `test_skills.py` / `test_tools.py`.

---

## 6. Test result

The suite was **created but not executed** in this session (per the run
instruction for generation). Command to run:

```
py -3 -m pytest skills/testing/ofbiz-shipment -q
```

`test_live_scenarios.py` skips at collection unless `RUN_AGENT_EVALS=1` and the
live Redis/Qdrant/LiteLLM/OFBiz stack (ToolCorrectness ≥ 0.9,
TaskCompletion ≥ 0.85). Offline DeepEval scenarios (`test_scenarios.py`) use
real `BaseMetric` subclasses over `LLMTestCase` with deterministic metrics — no
judge model, no network.

---

## 7. Frontend switch (**applied**)

Location: `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx`. `:8089` (O2C) stays
the default; a `domain` selector in the API Config modal rewrites the three
endpoints:

```ts
export const AGENT_DOMAINS = {
  shipment: { label: 'Shipment', port: 8092 },
  // orders: 8089, purchaseorder: 8090, accounting: 8091, … as domains land
};

export const urlsForDomain = (domain: AgentDomain) => { /* …/chat|/auth|/refresh */ };
```

The quick-prompt bar swaps per domain via `quickPromptsFor(config.domain)`:
`shipment` presets are **Create Shipment**, **Confirm Delivery**,
**Close Shipment**, **Archive Shipment**. The authenticated header also prints
the active domain label.

---

## 8. Open items

1. Run the offline suite once (`py -3 -m pytest skills/testing/ofbiz-shipment`)
   and record the pass/skip counts here.
2. Live DeepEval run — ops task once the stack is up (`RUN_AGENT_EVALS=1`).
3. `MCP_SERVER_URL` in `.env.example` is a legacy key kept for parity with the
   blueprint; `MCP_BASE_URL` is the one the tools read.
4. `docdev/shipment_domain.md` says "No shipment test suite exists yet" and
   "Frontend still points at the O2C agent"; both statements are now stale —
   the suite (this repo) and the domain switch exist.
