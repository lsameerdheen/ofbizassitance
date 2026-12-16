# Accounting Agent — Generation Document

## Objective

Create the accounting domain agent under `agents/accounting/`, mirroring
`agents/orders/` (O2C) and `agents/purchaseorder/` (P2P). Accounting is deployed
as its own container and follows the same folder structure and runtime shape.

## Reference

- `accounting.md` — OFBiz accounting domain file (invoices, payments, general
  ledger, financial accounts, budgets, taxes, fixed assets). It already contains
  business operations, state machines, formulas, rules `R-ACCT-001..007`,
  materialized views and CRUD patterns — these are authoritative and are copied
  verbatim into the skill files.
- `agents/purchaseorder/` — reference P2P implementation; this document is
  modelled on `purchase_order_domain.md`.

## Accounting operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create invoice (AP/AR) + lines | `invoicing` |
| 5.2 | Approve / send / void invoice | `invoicing` |
| 6.1 | Apply payment to invoice | `payments` |
| 6.2 | Settle / cancel payment | `payments` |
| 7.1 | Post GL transaction (double-entry) | `ledger` |
| 7.2 | Reconcile financial account | `ledger` |
| 8.1 | Budget create / revise / track | `budgeting` |
| 8.2 | Budget vs actual review | `budgeting` |
| 9.1 | Fixed-asset register / depreciate | `assets` |
| 10.1 | Close accounting period | orchestrator |
| 10.2 | Archive accounting period | orchestrator |

## Architecture

Same agentic architecture as `agents/orders`, deployed per domain:
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/accounting/server.py FastAPI, port 8091
│
▼
agents/accounting/agentworkflow.py LangGraph auth/chat state machine
│ + LoadBalancedAgentPool (AGENT_POOL_SIZE)
▼
agents/accounting/agent.py orchestrator (Deep Agent)
│ decide() → RouteDecision Jev / System One, one call per turn
│ route ∈ {invoicing, payments, ledger, budgeting, assets, router}
│ clarify / escalate short-circuit before any tool call
│ verify() → cheap R-ACCT structural checks
▼
subagents/{invoicing,payments,ledger,budgeting,assets}_agent.py
│ each: narrow tool group + narrow skill file scope
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/accounting ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer (`AsyncRedisSaver`), thread key
  `user:<user_id>:accounting`. Conversation messages survive across requests.
- **Long-term:** Qdrant store (`AsyncQdrantStore`, collection
  `ofbiz_accounting_memories`), plus a digest (`memorycompress.py`) carried in
  state and projected to `./memory/<thread_id>.md`.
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

Accounting uses accounting file names (invoicing, payments, ledger, budgeting,
assets, closure) — not the O2C/P2P names. The tree lives directly under
`skills/`.
agents/accounting/skills/
├── SKILL.md ← entry point (name + description frontmatter)
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── accounting-domain.md ← distilled from accounting.md
│
├── _shared/ ← domain-wide preloaded
│ ├── 00-overview.md
│ ├── 01-terms.md
│ ├── 02-guard-rails.md ← state machines + R-ACCT-001..007
│ ├── 03-formulas.md ← from accounting.md §3
│ ├── 04-table-map.md
│ └── 05-compliance.md
│
├── 05-invoicing/ ← operation group: invoicing
│ ├── 05.1-invoice-create.md
│ └── 05.2-invoice-status.md
│
├── 06-payments/ ← operation group: payments
│ ├── 06.1-payment-apply.md
│ └── 06.2-payment-settle.md
│
├── 07-ledger/ ← operation group: ledger
│ ├── 07.1-gl-post.md
│ └── 07.2-fin-account-reconcile.md
│
├── 08-budgeting/ ← operation group: budgeting
│ ├── 08.1-budget-create.md
│ └── 08.2-budget-review.md
│
├── 09-assets/ ← operation group: assets
│ └── 09.1-fixed-asset.md
│
└── 10-closure/ ← operation group: closure
├── 10.1-period-close.md
└── 10.2-period-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
accounting`, `operation_group`, `operation_type`, `primary_tables`,
`applies_rules`, `formulas`, `requires`, `provides`, `signals`, `tags`) and a
body with Purpose / Preconditions / Procedure / Postconditions / Constraints /
Evidence.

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
| `invoicing` | `skills/05-invoicing/05.1-invoice-create.md` |
| `payments` | `skills/06-payments/06.1-payment-apply.md` |
| `ledger` | `skills/07-ledger/07.1-gl-post.md` |
| `budgeting` | `skills/08-budgeting/08.1-budget-create.md` |
| `assets` | `skills/09-assets/09.1-fixed-asset.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for any write that is amount-sensitive, follows a
prior failure, or is one of `apply_payment / settle_payment / void_invoice /
post_gl_transaction / close_period / archive_period`.

## Guard-rails (business rules)

Copied verbatim from `accounting.md` §4 and enforced in tools, the policy and
`verify()` — never trusted to the LLM alone.

| Rule | Meaning |
|------|---------|
| R-ACCT-001 | Every `acctg_trans` must have entries where `Σ debit = Σ credit`. |
| R-ACCT-002 | `payment_application.amount_applied` cannot exceed `invoice.outstanding` at apply time. |
| R-ACCT-003 | Invoices in `PAID` or `VOID` are read-only (immutable except via reversal). |
| R-ACCT-004 | `gl_reconciliation` must reference a `gl_account` with `gl_account_type` = `BALANCE_SHEET` or `INCOME_STATEMENT`. |
| R-ACCT-005 | `fixed_asset.depreciation` requires `purchase_date`, `expected_end_of_life`, and a `fixed_asset_dep_method`. |
| R-ACCT-006 | A payment can only be settled when `payment_method_type` has a configured `payment_method_type_gl_account`. |
| R-ACCT-007 | Tax lines must be derived from `tax_authority_rate_product` where `from_date <= invoice_date <= thru_date`. |

State machines enforced in tools and `verify()`:

- **Invoice** (`invoice.status_id`) — `INVOICE_CREATED → INVOICE_APPROVED →
  INVOICE_SENT → INVOICE_PAID`, with `↘ INVOICE_VOID` and `INVOICE_APPROVED →
  INVOICE_REJECTED`. `VOID` requires `payment_applied = 0`; `PAID` requires
  `outstanding_amount = 0`.
- **Payment** (`payment.status_id`) — `PAYMENT_NOT_RECEIVED → PAYMENT_RECEIVED
  → PAYMENT_SETTLED`, with `↘ PAYMENT_DECLINED` and `↘ PAYMENT_CANCELLED`.

Additional controls:

- **No skill releases a payment.** The furthest state the agent may set is
  `INVOICE_SENT` (AP) or `INVOICE_APPROVED` (AR); settlement and disbursement
  require human confirmation.
- Human confirmation (`interrupt_on` in `agent.py`) for `void_invoice`,
  `apply_payment`, `settle_payment`, `post_gl_transaction`, `close_period`.
- Segregation of duties: invoice entry and payment approval SHOULD use
  different logins.
- All formulas from `accounting.md` §3 are computed in tools, never trusted to
  the LLM: `invoice_item_total`, `invoice_subtotal`, `invoice_total`,
  `invoice_outstanding`, `gl_account_balance`, `budget_variance`,
  `budget_utilization_pct`, `straight_line_depreciation`,
  `annual_effective_tax_rate`, `fin_account_balance`.

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Invoice | `createInvoice`, `createInvoiceItem`, `createInvoiceRole`, `createInvoiceTerm`, `setInvoiceStatus`, `createAcctgTransForPurchaseInvoice`, `createAcctgTransForSalesInvoice` | accounting |
| Payment | `createPayment`, `createPaymentApplication`, `setPaymentStatus`, `createAcctgTransForPayment` | accounting |
| GL | `createAcctgTrans`, `createAcctgTransEntry`, `postAcctgTrans` | accounting |
| Reconciliation | `createGlReconciliation`, `createGlReconciliationEntry` | accounting |
| Budget | `createBudget`, `createBudgetItem`, `createBudgetReview`, `updateBudget` | accounting |
| Fixed asset | `createFixedAsset`, `createFixedAssetMaint`, `createFixedAssetStdCost` | accounting |
| Lookup | `performFind` | common |

Invoice types: `PURCHASE_INVOICE` (vendor bill), `SALES_INVOICE` (AR),
`PURCH_RTN_INVOICE` (vendor debit memo), `SALES_RTN_INVOICE` (customer credit
memo).

## Ports and environment

| Component | Default |
|-----------|---------|
| Accounting agent | **8091** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/accounting` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`, `ACCT_PAYMENT_TOLERANCE`,
`ACCT_PRICE_TOLERANCE`. Set `MCP_BASE_URL` explicitly end-to-end.

## Deployment

```bash
docker build -f agents/accounting/Dockerfile_accounting -t ofbiz-accounting-agent .
docker run -p 8091:8091 --env-file agents/accounting/.env ofbiz-accounting-agent
Container runs python server.py, exposes :8091, health-checks /healthz.

Status / follow-ups
Runtime modules, subagents, tool groups and the full skills tree must be
generated from this document.

No accounting test suite exists yet; mirror skills/testing/ofbiz-agents/
for unit coverage of decide(), verify() and the R-ACCT tool guard-rails.

Frontend still points at the O2C agent; add a domain switch (or a second base
URL) to target :8091.