# Product Domain Agent — Generation Report

Source document: `docdev/product_domain.md` (**table catalogue only** — no
business rules, state machine or formulas)
Reference table catalogue: `ofbiz-knowledge/domains/product.md` plus
`product_price*.md`, `product_promo*.md`
Blueprint: `agents/purchaseorder/` (P2P) for the tree; `agents/party/` for the
completed report/test shape
Generated: 2026-12-12
Port: **8095**

---

## 1. Reconciliation note (Phase A)

| Doc requirement | Implementation | Match |
|-----------------|----------------|-------|
| Port 8095, `/auth` `/refresh` `/chat` `/healthz` | `server.py`, `config.py` (`PORT` default 8095) | ✅ |
| `LoadBalancedAgentPool` + LangGraph auth/chat machine | `agentworkflow.py` (`AGENT_POOL_SIZE`) | ✅ |
| Routes: catalogue, pricing, sourcing, router | `systemonedecition.py` `_SKILL_FOR` | ✅ |
| 3 subagents + orchestrator-owned 8.1 / 8.2 | `agent.py` + `subagents/` + `CLOSURE_TOOLS` | ✅ |
| `decide()` / `verify()` separation | `systemonedecition.py` | ✅ |
| Skills tree exactly as documented | `skills/` (see §2) | ✅ |
| Thread key `user:<user_id>:product` | `agentworkflow.py` | ✅ |
| Qdrant collection `ofbiz_product_memories` | `config.py`, `.env.example` | ✅ |
| `interrupt_on`: `create_product_price`, `create_product_promo`, `update_product_average_cost`, `discontinue_product`, `archive_product` | `agent.py` | ✅ |
| `approval_required`: `create_product`, `create_product_price`, `create_product_promo`, `create_supplier_product`, `update_product_average_cost`, `discontinue_product`, `archive_product` | `systemonedecition.py` `_APPROVAL_ACTIONS` | ✅ |
| MCP mounts for product writes / lookups | `tools/ofbiz_tools.py`, `config.py` (`/mcp/catalog`, `/mcp/common`) | ✅ (mount substituted, see D-2) |
| `PRODUCT_TERMINAL_STATUSES` (R-PROD-IMM) | `.env.example`, tools, `systemonedecition.py` | ✅ (TODO-REVIEW) |
| `PROD_PRICE_TOLERANCE` variance guard-rail (A-3) | `.env.example`, tools, `systemonedecition.py` | ✅ (TODO-REVIEW) |
| Guard-rails R-PROD-001 … R-PROD-005, R-PROD-IMM, R-PROD-000 | `skills/_shared/02-guard-rails.md`, tools, `verify()` | ✅ (all TODO-REVIEW except IMM/000) |
| No invented state machine | discontinue / archive via `product_attribute` markers | ✅ |
| Frontend switch to `:8095` | `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` | ✅ |

### TODO-REVIEW list

The source document is a table catalogue only. Every `R-PROD-*` rule is derived
from OFBiz entity semantics and marked `TODO-REVIEW` in
`skills/_shared/02-guard-rails.md`:

- **R-PROD-001** — `product_type_id` must reference an existing `product_type`.
- **R-PROD-002** — `PURCHASE` / `AVERAGE_COST` prices must be `>= 0`.
- **R-PROD-003** — `from_date` must be strictly before `thru_date` on dated
  price, price-rule, promo-code, category-membership and catalogue-category
  windows.
- **R-PROD-004** — a `supplier_product` / `vendor_product` party must already
  carry the `SUPPLIER` party role.
- **R-PROD-005** — a product GL mapping references a real `gl_account`; it is a
  cross-domain write rejected here (A-2).
- **R-PROD-IMM** — a product in `PROD_DISCONTINUED` / `PROD_ARCHIVED` is
  read-only except via the clause 8.1 / 8.2 closure (common).
- **R-PROD-000** — every **listed approval action** requires
  `approval_required=true` (common, A-1).

No formula is stated by the document; only structural helpers (H-1 … H-3) are
defined in `skills/_shared/03-formulas.md`.

### Phase A approvals

| Ref | Decision |
|-----|----------|
| **A-1** | R-PROD-000 is worded party-style — "every listed approval action" over the explicit seven-tool set — and tagged `common`, not `TODO-REVIEW`. |
| **A-2** | `createProductGlAccount` stays wired to the product write path but the tool, the `sourcing` subagent prompt and `verify()` all **reject** it with a pointer to the accounting agent. No `ledger` route, no cross-domain write. |
| **A-3** | `PROD_PRICE_TOLERANCE` (default `0.20`) is a TODO-REVIEW re-pricing / average-cost variance guard-rail, enforced in `create_product_price` / `update_product_average_cost` and in `verify()`; a confirmation retry uses `confirm_price_change=true`. |

---

## 2. Files generated

```
agents/product/
├── .env.example                        PORT=8095, PROD_PRICE_TOLERANCE,
│                                       PRODUCT_TERMINAL_STATUSES
├── Dockerfile_product                  python server.py, EXPOSE 8095, /healthz check
├── README.md
├── GENERATION_REPORT.md                ← this file
├── config.py
├── server.py
├── agentworkflow.py
├── agent_builder.py
├── memorycompress.py                   product / price / promo / supplier IDs
├── systemoneconnect.py
├── systemonedecition.py                decide() / verify() / closure_plan()
├── productskills.py                    ProductSkillMiddleware
├── agent.py                            orchestrator + closure gate/tools
├── subagents/
│   ├── __init__.py
│   ├── _factory.py                     SUPER/SIMPLE models + skill middleware
│   ├── _common.py                      per-subagent prompts + JSON contract
│   ├── catalogue_agent.py
│   ├── pricing_agent.py
│   └── sourcing_agent.py
├── tools/
│   ├── __init__.py
│   └── ofbiz_tools.py                  catalogue / pricing / sourcing / closure tools
└── skills/
    ├── SKILL.md, README.md, MANIFEST.yaml
    ├── assets/product-domain.md
    ├── _shared/00-overview … 05-compliance
    ├── 05-catalogue/05.1-product-create.md, 05.2-product-category.md
    ├── 06-pricing/06.1-product-price.md, 06.2-product-promo.md
    ├── 07-sourcing/07.1-supplier-product.md, 07.2-product-average-cost.md
    └── 08-closure/08.1-product-discontinue.md, 08.2-product-archive.md

skills/testing/ofbiz-product/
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

The generated FastMCP server mounts one app per real OFBiz module
(`ofbiz-mcp/src/apiserver/server.py`); there is **no `/mcp/product` mount**.
Every product write the tools perform targets `/mcp/catalog`, and every lookup
goes through `/mcp/common` `performFind`. Verified against
`ofbiz-mcp/src/apiserver/ofbiz_mcp/tools/catalog.py`:

`createProduct`, `updateProduct`, `createProductAttribute`,
`createProductCategory`, `addProductToCategory`, `createProdCatalog`,
`addProductCategoryToProdCatalog`, `createProductPrice`,
`createProductPriceRule`, `createProductPromo`, `createProductPromoCode`,
`createSupplierProduct`, `createVendorProduct`, `createProductAverageCost`;
`performFind` (common). `createProductGlAccount` is exposed on
`/mcp/accounting` and is deliberately not called (A-2).

### Service substitutions (documented in `skills/assets/product-domain.md`)

| Documented | Finding | Resolution |
|------------|---------|------------|
| `/mcp/product` write mount | The generated server has no `product` module; product services live in `catalog` | All writes target `/mcp/catalog`. |
| `addProductCategoryMember` | Not exposed under that name | `addProductToCategory` (same OFBiz service). |
| `addProdCatalogCategory` | Not exposed under that name | `addProductCategoryToProdCatalog` (same OFBiz service). |
| `createProductAttribute` | Not in the doc verb list but exposed | Wrapped so Clause 5.1 persists attributes in the same turn. |
| `createProductPrice.priceWithoutTax` / `priceWithTax` | Not parameters of the generated service | Pass `price` plus `taxInPrice`, `taxPercentage`, `taxAuthPartyId`, `taxAuthGeoId`; OFBiz derives the split. |
| `createProductPromo.productPromoId` | Not a parameter of the generated service | OFBiz assigns the ID; the tool resolves `productPromoId` from the response. |
| `createProductPriceRule.productPriceRuleId` | Not a parameter | OFBiz assigns the ID; the tool resolves it from the response. |
| `createProductPromoCode.promoCode` / `promoText` | Not parameters | `productPromoCodeId` **is** the redeemable code. |
| `product.status_id` / `product_status` | No status table and no status column | Status derived from `product_attribute` markers `PRODUCT_STATUS`, `DISCONTINUED=Y`, `ARCHIVED=Y` plus `sales_discontinuation_date` (TODO-REVIEW). |
| `product_promo.from_date` / `thru_date` | `product_promo` has no date columns | Window stored on `product_promo_code`; R-PROD-003 validates it there (TODO-REVIEW). |
| in-place re-price / re-cost | `from_date` is part of the `product_price` / `product_average_cost` key | A change is a new `createProductPrice` / `createProductAverageCost` row with a new `from_date`. |
| `deleteProduct` | No product delete service | `discontinue_product` then `archive_product`. |
| `createProductGlAccount` | Exposed on `/mcp/accounting`, not the product module | Rejected by the tool, the `sourcing` subagent and `verify()`; handed to the accounting agent (R-PROD-005, A-2). |

---

## 4. Deviations from the blueprint / doc

| # | Deviation | Reason |
|---|-----------|--------|
| D-1 | `_APPROVAL_ACTIONS` is exactly the seven tools the doc lists; R-PROD-000 is worded as "every **listed approval action**". `interrupt_on` is the doc's five-tool subset. | The doc's approval list and `interrupt_on` set are authoritative; making every write interruptible adds triggers the doc does not list. Approved as A-1. |
| D-2 | Product writes use `/mcp/catalog`, and two membership services are called under their generated names (`addProductToCategory`, `addProductCategoryToProdCatalog`). `createProductPromoCode` has no `promoCode`/`promoText`; `createProductPrice` has no `priceWithoutTax`/`priceWithTax`. | The generated server mounts only the 13 real OFBiz modules and its catalog wrapper omits those parameters. Verified against `catalog.py`; recorded in `skills/assets/product-domain.md`. |
| D-3 | `PRODUCT_TERMINAL_STATUSES` is a configuration key (`PROD_DISCONTINUED,PROD_ARCHIVED`) and status is derived from `product_attribute` markers, not a status table. | The table catalogue has no `product_status` table and no `product.status_id`; R-PROD-IMM names terminal states but the doc attaches no status catalogue. TODO-REVIEW. |
| D-4 | The promo validity window lives on `product_promo_code`, not `product_promo`. | `product_promo` has no `from_date` / `thru_date` columns. TODO-REVIEW. |
| D-5 | `createProductGlAccount` is rejected by the tool, the `sourcing` prompt and `verify()`. | Cross-domain write owned by the accounting agent (R-ACCT-001). Approved as A-2. |
| D-6 | `PROD_PRICE_TOLERANCE` (default `0.20`) blocks large re-prices / average-cost changes unless `confirm_price_change=true`. | The doc asks for a variance guard-rail without a formula; the threshold is explicit and reviewable. Approved as A-3; TODO-REVIEW. |
| D-7 | Clauses 8.1 / 8.2 run through an orchestrator-owned path (`closure_plan` → `_closure_gate` → `discontinue_product` / `archive_product`), parsing a product ID and requiring an explicit confirmation. | The doc assigns closure to the orchestrator and no subagent owns closure tools. |
| D-8 | `verify()` is a **structural** reply verifier over R-PROD-001 … R-PROD-005 and Clauses 8.1 / 8.2; the hard guard-rails live in the tool layer. | Matches the P2P / party pattern — the tool owns the database row. |
| D-9 | `tools/ofbiz_tools.py` does **not** connect to MCP at import; each tool opens a short-lived `fastmcp.Client`. | Avoids blocking import and keeps the module importable in tests. |
| D-10 | `memorycompress.py` is rebranded to product / price / promo / supplier IDs (`PROD`, `PRICE`, `PROMO`, `SUP`). | The blueprint's P2P and shipment prefixes do not occur in this domain. |
| D-11 | `get_product`, `get_product_price` and `get_product_sourcing` are read-only tools added beyond the verb list. | The doc lists `performFind` for lookups; these wrap the common reads and keep the subagents from inventing IDs. |

Files outside `agents/product/`: the test skill (`skills/testing/ofbiz-product/`)
and the frontend domain switch (§7). `agents/orders/` and
`agents/purchaseorder/` are untouched.

---

## 5. Guard-rail coverage

| Rule | Enforced in tools | Enforced in `verify()` | Test written |
|------|-------------------|------------------------|--------------|
| R-PROD-001 valid product type | `_require_product_type` in `create_product` / `update_product` | `product` intent | ✅ |
| R-PROD-002 non-negative PURCHASE / AVERAGE_COST price | `create_product_price` (`NON_NEGATIVE_PRICE_TYPES`) | `product_price` intent | ✅ |
| R-PROD-003 `from_date` < `thru_date` | `_validate_window` in price / rule / promo-code / category-member / catalogue-category / supplier-product | `product_price`, `product_promo`, `supplier_product` intents | ✅ |
| R-PROD-004 supplier must carry `SUPPLIER` role | `_require_supplier_role` in `create_supplier_product` / `create_vendor_product` | `supplier_product` / `vendor_product` intents | ✅ |
| R-PROD-005 GL account exists (A-2) | `create_product_gl_account` raises before any MCP call; `_require_gl_account` is the read-side helper | any `product_gl_account` reply is a violation | ✅ |
| R-PROD-IMM terminal product is read-only | `_require_mutable_product` on every write | discontinue / archive reply guards | ✅ |
| R-PROD-000 listed writes need approval | `systemonedecition._APPROVAL_ACTIONS` (consumed by `agent.py`) | — | ✅ |
| A-3 price / average-cost variance | `_exceeds_tolerance` in `create_product_price` / `update_product_average_cost` | re-price reply guard | ✅ |
| Clause 8.1 discontinue | `discontinue_product` | `product_discontinue` intent | ✅ |
| Clause 8.2 archive requires deactivation | `archive_product` | `product_archive` intent | ✅ |

Route tables, the approval set, the `interrupt_on` set and the `_SKILL_FOR` /
`_CLOSURE_SKILL` paths are covered by `test_routing.py` / `test_skills.py` /
`test_tools.py`.

---

## 6. Test result

The suite was **created but not executed** in this session (per the run
instruction for generation). Command to run:

```
py -3 -m pytest skills/testing/ofbiz-product -v
```

or `py -3 skills/testing/ofbiz-product/tests/run.py` (the shim forwards to
pytest). The offline suite needs no Redis, Qdrant, MCP server or LLM: it imports
only the deterministic modules (`systemonedecition`, `memorycompress`) and the
skills tree, with a stubbed `fastmcp` for the tool-group and A-2 checks.

`test_live_scenarios.py` skips at collection unless `RUN_AGENT_EVALS=1` and the
live Redis/Qdrant/LiteLLM/OFBiz stack is up (ToolCorrectness ≥ 0.9,
TaskCompletion ≥ 0.85). Offline scenarios use deterministic metrics — no judge
model, no network.

Syntax-only validation this pass: every `agents/product` Python file passes
`py -3 -m py_compile` (`COMPILE OK`).

---

## 7. Frontend switch

Location: `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx`. Added
`product: { label: 'Product', port: 8095 }` to `AGENT_DOMAINS` and
`QUICK_PROMPTS_BY_DOMAIN.product` (**Create Product**, **Set Price**,
**Map Supplier**, **Discontinue Product**). `config.test.js` was extended to
assert the new entry, the `:8095` URLs and the prompts.

**Pre-existing gap (not introduced here):** the checked-in
`ofbiz_agent_chat.tsx` is a domain-registry stub. It does not export
`DEFAULT_CONFIG`, `urlsForDomain`, `quickPromptsFor`, `ACCOUNTING_QUICK_PROMPTS`
or `MOCK_BOT_RESPONSES`, which `config.test.js` imports, and `App.jsx` expects a
default component export. The full UI currently exists only in
`dist/assets/index-*.js`. The product entry follows the same pattern as the
earlier `facility_inventory` / `party` entries; restoring the full component is a
separate frontend task.

---

## 8. Open items

1. Run the offline suite once
   (`py -3 -m pytest skills/testing/ofbiz-product`) and record the pass/skip
   counts here.
2. Live DeepEval run once the stack is up (`RUN_AGENT_EVALS=1`).
3. Confirm the `PRODUCT_TERMINAL_STATUSES` set, the `PROD_*` status derivation
   and the R-PROD-001 … R-PROD-005 semantics with OFBiz ops (all `TODO-REVIEW`).
4. Confirm the `PROD_PRICE_TOLERANCE` default (`0.20`) with the product/buying
   owners (A-3, `TODO-REVIEW`).
5. `agentworkflow.py` still builds its auth/health bridge client from
   `MCP_SERVER_URL` (default `http://localhost:8000/mcp`) and calls legacy
   `ofbizserver_*` tools. The product tools do not use it, but the bridge must
   be repointed at the per-domain mounts or removed before an end-to-end run.
6. Revisit the `/mcp/catalog` mount + service-name substitutions if the
   generated MCP server later exposes a `product` module or the original
   membership names.
