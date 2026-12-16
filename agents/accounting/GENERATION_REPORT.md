# Accounting Domain Agent — Generation Report

Source document: `docdev/accounting_domain.md` (authoritative; **no**
`TODO-REVIEW` rules)
Blueprint: `agents/purchaseorder/` (P2P), structure mirrored 1:1
Generated: 2026-12-10
Port: **8091**

---

## 1. Reconciliation note (Phase A — approved)

| Doc requirement | Implementation | Match |
|-----------------|----------------|-------|
| Port 8091, `/auth` `/refresh` `/chat` `/healthz` | `server.py`, `config.py` (`PORT` default 8091) | ✅ |
| `LoadBalancedAgentPool` + LangGraph auth/chat machine | `agentworkflow.py` (`AGENT_POOL_SIZE`) | ✅ |
| Routes: invoicing, payments, ledger, budgeting, assets, router | `systemonedecition.py` `_SKILL_FOR` | ✅ |
| 5 subagents + orchestrator-owned 10.1 / 10.2 | `agent.py` + `subagents/` + `CLOSURE_TOOLS` | ✅ |
| `decide()` / `verify()` separation | `systemonedecition.py` | ✅ |
| Skills tree exactly as documented | `skills/` (see §4) | ✅ |
| Thread key `user:<user_id>:accounting` | `agentworkflow.py` | ✅ |
| Qdrant collection `ofbiz_accounting_memories` | `config.py`, `.env.example` | ✅ |
| `interrupt_on` for void/apply/settle/post/close/archive | `agent.py` | ✅ (see deviation D-1) |
| Formulas computed in tools | `tools/ofbiz_tools.py` F-1 … F-10 | ✅ |
| MCP mount `/mcp/accounting` + `/mcp/common` | `tools/ofbiz_tools.py` | ✅ |

`accounting_domain.md` is one of the two authoritative documents, so no rule
was promoted or demoted. **TODO-REVIEW rules: none.**

---

## 2. Files generated

```
agents/accounting/
├── .env.example
├── Dockerfile_accounting
├── README.md
├── GENERATION_REPORT.md          ← this file
├── config.py
├── server.py
├── agentworkflow.py
├── agent_builder.py
├── memorycompress.py
├── systemoneconnect.py
├── systemonedecition.py
├── accountingskills.py
├── agent.py
├── subagents/
│   ├── __init__.py
│   ├── _factory.py               SUPEr/SIMPLE models + skill middleware
│   ├── _common.py                per-subagent prompts + JSON contract
│   ├── invoicing_agent.py
│   ├── payments_agent.py
│   ├── ledger_agent.py
│   ├── budgeting_agent.py
│   └── assets_agent.py
├── tools/
│   ├── __init__.py
│   └── ofbiz_tools.py            F-1…F-10, 19 tools, 6 tool groups
└── skills/
    ├── SKILL.md, README.md, MANIFEST.yaml
    ├── assets/accounting-domain.md
    ├── _shared/00-overview … 05-compliance
    ├── 05-invoicing/05.1-invoice-create.md, 05.2-invoice-status.md
    ├── 06-payments/06.1-payment-apply.md, 06.2-payment-settle.md
    ├── 07-ledger/07.1-gl-post.md, 07.2-fin-account-reconcile.md
    ├── 08-budgeting/08.1-budget-create.md, 08.2-budget-review.md
    ├── 09-assets/09.1-fixed-asset.md
    └── 10-closure/10.1-period-close.md, 10.2-period-archive.md

skills/testing/ofbiz-accounting/
├── SKILL.md
├── run.ps1 / run.sh
└── tests/
    ├── conftest.py, support.py, run.py, __init__.py
    ├── test_routing.py
    ├── test_verify.py
    ├── test_skills.py
    ├── test_memory.py
    ├── test_tools.py              formulas F-1…F-10, tool groups, state machines
    ├── test_scenarios.py          DeepEval (offline, deterministic metrics)
    └── test_live_scenarios.py     gated: RUN_AGENT_EVALS=1
```

---

## 3. Service verification

Every service string the tools call was checked against
`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/accounting.py` and `common.py`:
**21/21 resolved, 0 missing.**

### Service substitutions (documented in `skills/assets/accounting-domain.md`)

| Documented | Finding | Resolution |
|------------|---------|------------|
| `createAcctgTransForPayment` | **not an OFBiz service at all** | No regeneration needed: payment GL is covered by `createAcctgTransAndEntriesForIncomingPayment` / `createAcctgTransAndEntriesForOutgoingPayment` (both already mounted) or explicitly by `post_gl_transaction`. |
| `archive_period` (Clause 10.2) | no `archive*` accounting service exists | `performFind` on `CustomTimePeriod` + `AcctgTransEntry`; tool returns `service_substitution` evidence. |
| `fixed_asset_dep_method` column (R-ACCT-005) | OFBiz models it as `fixed_asset_dep_method` rows | `create_fixed_asset` writes `createFixedAsset` then `createFixedAssetDepMethod`. |
| `createPayment` | present, unused | Payments are created upstream (O2C/P2P); accounting applies/settles them. |
| `createAcctgTransForPurchaseInvoice` / `…SalesInvoice` | present, unused | One posting path (`post_gl_transaction`) keeps R-ACCT-001 in one place. |
| `createFixedAssetMaint` / `createFixedAssetStdCost` | present, unused | Clause 9.1 registers/depreciates; `get_fixed_asset` reads maint/std-cost. |
| `setGlReconciliationStatus` | present, unused | Clause 7.2 leaves the reconciliation `GLREC_IN_PROGRESS`; completion is a human step. |

---

## 4. Deviations from the blueprint / doc

| # | Deviation | Reason |
|---|-----------|--------|
| D-1 | `archive_period` **is** in `interrupt_on` + `approval_required`, although the doc body's `interrupt_on` sentence lists only `void_invoice, apply_payment, settle_payment, post_gl_transaction, close_period`. | The doc's §4 acceptance table and `docdev/prompt.txt` require human confirmation for archiving; the body sentence is an omission. |
| D-2 | `_REQUIRED_IDS` clarification requires **every** listed ID, not just one. (`("payments","apply")` needs both `has_payment_id` and `has_invoice_id`.) The P2P-inherited `has_party_id` requirement for fixed-asset creation was dropped. | The P2P blueprint clarifies only when *none* are present. For cash application, an invoice ID without a payment ID (or vice versa) cannot execute, so a partial match now clarifies with all missing fields. Registering a fixed asset takes no owner party. |
| D-3 | `tools/ofbiz_tools.py` does **not** connect to MCP at import (the P2P blueprint's `ofbiz_tools.py` runs `asyncio.run(_startupmcp())`). | Avoids blocking import and makes the module importable in tests. Tools open a short-lived `fastmcp.Client` per call. |
| D-4 | `subagents/_factory.py` keeps the literal SUPER/SIMPLE LiteLLM gateway settings from the blueprint. | Verbatim mirror; change centrally if the gateway moves. |
| D-5 | `memorycompress.py` was rebranded to accounting IDs (`INV|BILL`, `PAY|PMT`, `ACCTG|GL`, `BDG|BUD`, `FA|AST`) and accounting approval intents. | The blueprint's P2P prefixes (`REQ`, `PO`, `GRN`, `RTV`) do not occur in this domain. |
| D-6 | `agent_builder.MemoryHandles.build_store()` lazily calls `__aenter__()` when the handles are unset. | The blueprint calls `build_store()` without entering the async context, so it returns `(None, None)` and silently loses Redis + Qdrant persistence. The lazy guard keeps the blueprint's call site and satisfies "Redis checkpointer + Qdrant store" from `accounting_domain.md` §Context persistence. |
| D-7 | Clause 10.1 / 10.2 are executed by a deterministic orchestrator path (`closure_plan` → `_closure_gate` → `_execute_closure`) instead of being routed to a subagent; the period ID is parsed from the request and a second explicit confirmation (**"confirm"**) is required before the tool runs. | The spec assigns closure to the orchestrator, and the ledger subagent has no closure tools. A deterministic path makes the "close/archive is orchestrator-owned" rule true even when the LLM mislabels the domain, and keeps the human-approval gate (`approval_required`, `interrupt_on`) enforceable without an extra agent hop. |
| D-8 | `close_period` runs a best-effort `performFind(AcctgTrans, isPosted=N)` window check before calling `closeFinancialTimePeriod` and is idempotent when the period is already closed; `archive_period.entry_count` counts organization-wide `AcctgTransEntry` rows and says so via `entry_scope`. | Clause 10.1 requires "not already closed" and "all transactions posted and balanced"; a failed precheck query (if the entity does not expose `isPosted`) is logged and reported as `precheck: skipped`, never silently treated as clean. `AcctgTransEntry` has no period column, so an exact per-period entry count needs a join that no MCP tool exposes. |

Files outside `agents/accounting/`: the test skill
(`skills/testing/ofbiz-accounting/`) and, after explicit approval, the frontend
domain switch (§7: `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` + two spec
files). `agents/orders/` and `agents/purchaseorder/` are untouched.

---

## 5. Guard-rail coverage

| Rule | Enforced in tools | Enforced in `verify()` | Tested |
|------|-------------------|------------------------|--------|
| R-ACCT-001 balanced double entry | `post_gl_transaction` | `gl_transaction` intent | ✅ |
| R-ACCT-002 apply ≤ outstanding | `apply_payment` | `payment_application` | ✅ |
| R-ACCT-003 PAID/VOID read-only | `set_invoice_status`, `void_invoice`, `apply_payment` | `invoice_status` / `invoice_void` | ✅ |
| R-ACCT-004 reconcilable GL type | `reconcile_financial_account` | `gl_reconciliation` | ✅ |
| R-ACCT-005 depreciation inputs | `create_fixed_asset`, `depreciate_fixed_asset` | `fixed_asset*` | ✅ |
| R-ACCT-006 GL-mapped method type | `settle_payment` | `payment_settlement` | ✅ |
| R-ACCT-007 tax source | `create_invoice` (tax via authority rate) | `invoice` + `tax_source` | ✅ |
| Clause 10.1 close period | `close_period` | `period_close` → `is_closed` | ✅ |
| Clause 10.2 archive only a closed period | `archive_period` | `period_archive` → `is_closed` | ✅ |

State machines (invoice, payment), the approval set and `_SKILL_FOR` paths are
covered by `test_routing.py` / `test_skills.py`.

---

## 6. Test result

```
py -3 -m pytest skills/testing/ofbiz-accounting -q
90 passed, 1 skipped
```

The single skip is `test_live_scenarios.py`, which requires
`RUN_AGENT_EVALS=1` plus the live Redis/Qdrant/LiteLLM/OFBiz stack
(ToolCorrectness ≥ 0.9, TaskCompletion ≥ 0.85).

Offline DeepEval scenarios (`test_scenarios.py`) run real `BaseMetric`
subclasses over `LLMTestCase` with deterministic metrics — no judge model, no
network.

Frontend suite (after the domain-switch change in §7):

```
node node_modules/vitest/vitest.mjs run
Test Files  4 passed (4)
     Tests  33 passed (33)
```

`node node_modules/vite/bin/vite.js build` also succeeds. (Node is not on
`PATH` on this machine; `skills/testing/ofbiz-frontend/run.ps1` now falls back
to the bundled `prisma-python` node 26.5.0 and drives vitest directly.)

Local import smoke test (stubbed `fastmcp`, since it is only installed in the
container):

```
agent ok
tool groups {'INVOICING_TOOLS': 4, 'PAYMENT_TOOLS': 4, 'LEDGER_TOOLS': 3,
             'BUDGETING_TOOLS': 3, 'ASSET_TOOLS': 3, 'CLOSURE_TOOLS': 2}
Loaded skill: ofbiz-accounting.invoicing.create from 05.1-invoice-create.md
Loaded skill: ofbiz-accounting.invoicing.status from 05.2-invoice-status.md
```

---

## 7. Frontend switch (**applied — approved**)

Location: `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx`. `:8089` (O2C) stays
the default; a `domain` selector in the API Config modal (pre-login **and**
settings) rewrites the three endpoints:

```ts
export const AGENT_DOMAINS = {
  orders:     { label: 'Order-to-Cash', port: 8089 },
  accounting: { label: 'Accounting',     port: 8091 },
  // purchaseorder: 8090, shipment: 8092, … as domains land
};

export const urlsForDomain = (domain: AgentDomain) => { /* …/chat|/auth|/refresh */ };
```

The quick-prompt bar swaps per domain via `quickPromptsFor(config.domain)`:

| Domain | Presets |
|--------|---------|
| `orders` | Check Inventory, Create Sales Order, Invoice Status, Customer Credit (unchanged) |
| `accounting` | Invoice Status, Apply Payment, GL Balance, Close Period |

The authenticated header also prints the active domain label. `DEFAULT_CONFIG`
is unchanged apart from `domain: 'orders'`, so existing configs and tests
(`config.test.js`, `login.test.jsx`, `chat.test.jsx`) still pass — 33 tests
green.

**To add the next domain:** one entry in `AGENT_DOMAINS`, one array in
`QUICK_PROMPTS_BY_DOMAIN`. Nothing else in the UI is domain-specific.

---

## 8. Open items

1. **Frontend domain switch** — done (§7); next domains need one
   `AGENT_DOMAINS` entry + one preset array each.
2. Live DeepEval run — ops task once the stack is up (`RUN_AGENT_EVALS=1`).
3. `MCP_SERVER_URL` in `.env.example` is a legacy key kept for parity with the
   blueprint; `MCP_BASE_URL` is the one the tools read.
