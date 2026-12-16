# Purchase Order (Procure-to-Pay) Agent — Generation Document

## Objective

Create the purchase order domain agents under `agents/purchaseorder/`, mirroring
`agents/orders/` (O2C). Each OFBiz domain (order, purchase order, party, …) is
deployed as its own container and follows the same folder structure and runtime
shape.

## Reference

- `ofbiz-knowledge/` — OFBiz data architecture for purchasing, receiving and
  payables (see `agents/purchaseorder/skills/assets/p2p-domain.md` for the
  distilled subset).
- `agents/orders/` — the reference agentic architecture (server, workflow,
  orchestrator, subagents, skills, tools).

## P2P operational skills

These transactions manage the acquisition of goods, raw materials, or services
from vendors.

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create Purchase Requisition — submit internal demand requiring management approval | `requisition` |
| 5.2 | Approve Requisition — authorise demand for sourcing | `requisition` |
| 6.1 | Convert Requisition to Purchase Order — generate a vendor-facing PO from an approved requisition | `purchasing` |
| 6.2 | Create Purchase Order — issue a formal commitment (items, quantities, prices, delivery dates) | `purchasing` |
| 6.3 | Amend / Revise PO — change quantities, schedules or negotiated costs on an open PO | `purchasing` |
| 6.4 | Cancel PO — void a PO or individual lines before fulfilment | `purchasing` |
| 7.1 | Receive Goods (GR/GRN) — record arrival, increase inventory, create temporary liability | `receiving` |
| 7.2 | Process Vendor Return (RTV) — return defective or incorrect items to the supplier | `receiving` |
| 8.1 | Record Vendor Invoice (Enter Bill) — log the supplier bill | `payables` |
| 8.2 | 3-Way Match — reconcile PO ↔ goods receipt ↔ invoice | `payables` |
| 8.3 | Issue Debit Memo — reduce the amount owed for returns, shortages or price differences | `payables` |
| 9.1 | Close Order — complete a PO once all lines are received and invoiced | orchestrator |
| 9.2 | Archive Order — move completed PO data to long-term storage | orchestrator |

## Architecture

Same agentic architecture as `agents/orders`, deployed per domain:

```
ofbiz-agent-frontend
        │  /auth  /refresh  /chat  /healthz
        ▼
agents/purchaseorder/server.py            FastAPI, port 8090
        │
        ▼
agents/purchaseorder/agentworkflow.py     LangGraph auth/chat state machine
        │                                 + LoadBalancedAgentPool (AGENT_POOL_SIZE)
        ▼
agents/purchaseorder/agent.py             orchestrator (Deep Agent)
        │   decide()  → RouteDecision      Jev / System One, one call per turn
        │   route ∈ {requisition, purchasing, receiving, payables, router}
        │   clarify / escalate short-circuit before any tool call
        │   verify()  → cheap R-P2P structural checks
        ▼
subagents/{requisition,purchasing,receiving,payables}_agent.py
        │   each: narrow tool group + narrow skill file scope
        ▼
tools/ofbiz_tools.py ──► ofbiz-mcp  <base>/mcp/<domain> ──► OFBiz ERP
```

### Context persistence

- **Short-term:** Redis checkpointer (`AsyncRedisSaver`), thread key
  `user:<user_id>:p2p`. Conversation messages survive across requests.
- **Long-term:** Qdrant store (`AsyncQdrantStore`, collection
  `ofbiz_p2p_memories`), plus a digest (`memorycompress.py`) carried in state and
  projected to `./memory/<thread_id>.md`.
- Subagents are compiled with the same `checkpointer` and `store` handles, so
  each delegation keeps context without re-sending chat history. The
  orchestrator forwards only a compact packet:
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

1. `agentworkflow.py` routes the request to `ofbiz_assistant` (after token
   validation).
2. `agent_pool.invoke()` selects a pre-warmed worker (affinity by thread id).
3. `orchestrate_async()` calls `decide(user_text, memory_digest)` once.
4. `clarify` → user-facing clarification built from `missing_fields`.
   `escalate` → human handoff message. Neither calls a tool.
5. Otherwise the orchestrator dispatches one subagent with the packet.
6. The subagent reply is checked by `verify(reply)`; a violated rule returns an
   `error` with `violations` instead of a success.
7. `compress_memory()` merges the turn into the digest and writes the tiers.

## Skills folder structure

P2P uses P2P file names (requisition, purchase-order, receiving, payables,
closure) — not the O2C names. The tree lives directly under `skills/`.

```
agents/purchaseorder/skills/
├── SKILL.md                      ← entry point (name + description frontmatter)
├── README.md
├── MANIFEST.yaml
├── assets/
│   └── p2p-domain.md             ← OFBiz tables/keys distilled from ofbiz-knowledge
│
├── _shared/                      ← Clauses 1–4, 10, 11 (always loaded first)
│   ├── 00-overview.md            ← Clauses 1, 2
│   ├── 01-terms.md               ← Clause 3
│   ├── 02-guard-rails.md         ← Clauses 4.1–4.6 (state machines + R-P2P-001..011)
│   ├── 03-formulas.md            ← Clause 4.7
│   ├── 04-table-map.md           ← Clause 10
│   └── 05-compliance.md          ← Clause 11
│
├── 05-requisition/               ← Clause 5 — operation group: requisition
│   ├── 05.1-requisition-create.md
│   └── 05.2-requisition-approve.md
│
├── 06-purchase-order/            ← Clause 6 — operation group: purchase-order
│   ├── 06.1-requisition-to-po.md
│   ├── 06.2-po-create.md
│   ├── 06.3-po-amend.md
│   └── 06.4-po-cancel.md
│
├── 07-receiving/                 ← Clause 7 — operation group: receiving
│   ├── 07.1-goods-receipt.md
│   └── 07.2-vendor-return.md
│
├── 08-payables/                  ← Clause 8 — operation group: payables
│   ├── 08.1-vendor-invoice.md
│   ├── 08.2-three-way-match.md
│   └── 08.3-debit-memo.md
│
└── 09-closure/                   ← Clause 9 — operation group: closure
    ├── 09.1-po-close.md
    └── 09.2-po-archive.md
```

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain`,
`operation_group`, `operation_type`, `primary_tables`, `applies_rules`,
`formulas`, `requires`, `provides`, `signals`, `tags`) and a body with
Purpose / Preconditions / Procedure / Postconditions / Constraints / Evidence.

## Routing policy

Jev (System One) answers atomic `choice` / `noul` / `score` questions; the
deterministic policy in `systemonedecition.py` composes the `RouteDecision`:

| Condition | Route |
|-----------|-------|
| `wants_human` or `policy_exception` | `escalate` (super, urgent) |
| required ID missing for the domain/action | `clarify` with that field |
| ambiguity ≥ 0.65 | `clarify` (domain / action) |
| domain confidence < 0.55 | `router` (cross-cutting policy skill) |
| otherwise | the identified domain subagent |

`_SKILL_FOR` maps each route to one entry clause under the new tree:

| Route | Skill file |
|-------|-----------|
| `requisition` | `skills/05-requisition/05.1-requisition-create.md` |
| `purchasing` | `skills/06-purchase-order/06.2-po-create.md` |
| `receiving` | `skills/07-receiving/07.1-goods-receipt.md` |
| `payables` | `skills/08-payables/08.1-vendor-invoice.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for any write that is amount-sensitive, follows a
prior failure, or is one of `approve / receive / return / cancel`.

## Guard-rails (business rules)

Enforced in tools, the policy and `verify()` — never trusted to the LLM alone.

| Rule | Meaning |
|------|---------|
| R-P2P-001 | Requisition / PO line quantity > 0 |
| R-P2P-002 | Convert only a `REQ_APPROVED` requisition |
| R-P2P-003 | No amendment once the PO is completed/cancelled |
| R-P2P-004 | No PO/line cancellation once goods are received |
| R-P2P-005 | Receipts ≤ ordered × (1 + over-receipt tolerance) |
| R-P2P-006 | RTV quantity ≤ received quantity |
| R-P2P-007 | Invoice amount > 0, price within tolerance, else approval |
| R-P2P-008 | Invoiced quantity ≤ received quantity (3-way match) |
| R-P2P-009 | PO carries `SUPPLIER` + `BILL_FROM_VENDOR` roles |
| R-P2P-010 | Debit memo > 0, ≤ original invoice, with a reason |
| R-P2P-011 | Only completed POs may be archived |

Additional controls:

- No skill releases a payment; the furthest state is `INVOICE_READY`
  (Clause 11.3).
- Human confirmation (`interrupt_on` in `agent.py`) for `cancel_po`,
  `receive_goods`, `issue_debit_memo`; `approval_required` for requisition
  approval and out-of-tolerance invoices.
- Segregation of duties: requisition approval and PO creation SHOULD use
  different logins (Clause 11.2).

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Requisition | `createRequirement`, `createRequirementStatus`, `approveRequirement`, `updateRequirementsToOrdered` | inventory |
| Purchase order | `createOrderHeader`, `appendOrderItem`, `addOrderRole`, `createOrderItemShipGroup`, `createOrderItemChange`, `cancelOrderItem`, `cancelRemainingPurchaseOrderItems`, `changeOrderStatus`, `getOrderHeaderInformation`, `completePurchaseOrder`, `createOrderAttribute` | order |
| Receiving | `createShipment`, `createShipmentItem`, `createShipmentReceipt`, `quickReceivePurchaseOrder`, `createShipmentAndItemsForVendorReturn` | shipment, inventory |
| Payables | `createInvoice`, `createInvoiceItem`, `createInvoiceRole`, `setInvoiceStatus`, `createAcctgTransForPurchaseInvoice` | accounting |
| Lookup | `performFind` | common |

Invoice types: `PURCHASE_INVOICE` (vendor bill), `PURCH_RTN_INVOICE`
(debit memo).

## Ports and environment

| Component | Default |
|-----------|---------|
| P2P agent | **8090** (`PORT`) |
| O2C agent | 8089 |
| OFBiz MCP server | 8000, mounts `/mcp/<domain>` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`. See
`agents/purchaseorder/.env.example` for the full list, including
`MCP_BASE_URL`, `AGENT_POOL_SIZE`, `P2P_OVER_RECEIPT_TOLERANCE` and
`P2P_PRICE_TOLERANCE`. Set `MCP_BASE_URL` explicitly end-to-end (the O2C tool
module historically defaulted to `:8088`).

## Deployment

Each domain is its own container. Build the P2P image from the repository root:

```bash
docker build -f agents/purchaseorder/Dockerfile_purchaseorder -t ofbiz-p2p-agent .
docker run -p 8090:8090 --env-file agents/purchaseorder/.env ofbiz-p2p-agent
```

The container runs `python server.py`, exposes `:8090` and health-checks
`/healthz`.

## Status / follow-ups

- Runtime modules, subagents, tool groups and the full skills tree are in place.
- No P2P test suite exists yet; mirror `skills/testing/ofbiz-agents/` for unit
  coverage of `decide()`, `verify()` and the tool guard-rails.
- The frontend still points at the O2C agent; add a domain switch (or a second
  base URL) to target `:8090`.
