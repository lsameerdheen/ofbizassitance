# Product Agent — Generation Document

## Objective

Create the product domain agent under `agents/product/`, mirroring
`agents/orders/` and `agents/purchaseorder/`. Own container, same folder
structure and runtime shape.

## Reference

- `product.md` — **table catalogue only** (products, catalogs, categories,
  prices, promotions, product stores). No business-operations/rules section
  attached. Guard-rails must be derived and marked `TODO-REVIEW`.
- `agents/purchaseorder/` — reference implementation; this document is modelled
  on `purchase_order_domain.md`.

## Product operational skills

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 | Create product + attributes | `catalogue` |
| 5.2 | Manage product categories & catalogue | `catalogue` |
| 6.1 | Manage pricing (`product_price`, `product_price_rule`) | `pricing` |
| 6.2 | Manage promotions (`product_promo`) | `pricing` |
| 7.1 | Supplier-product / vendor-product mapping | `sourcing` |
| 7.2 | Product average cost & GL account mapping | `sourcing` |
| 8.1 | Close / discontinue product | orchestrator |
| 8.2 | Archive product | orchestrator |

## Architecture
ofbiz-agent-frontend
│ /auth /refresh /chat /healthz
▼
agents/product/server.py FastAPI, port 8095
│
▼
agents/product/agentworkflow.py LangGraph + LoadBalancedAgentPool
│
▼
agents/product/agent.py orchestrator (Deep Agent)
│ route ∈ {catalogue, pricing, sourcing, router}
│ verify() → R-PROD structural checks
▼
subagents/{catalogue,pricing,sourcing}_agent.py
│
▼
tools/ofbiz_tools.py ──► ofbiz-mcp <base>/mcp/product ──► OFBiz ERP

text

### Context persistence

- **Short-term:** Redis checkpointer, thread key `user:<user_id>:product`.
- **Long-term:** Qdrant collection `ofbiz_product_memories`, digest projected to
  `./memory/<thread_id>.md`.
- Subagents compiled with the same `checkpointer`/`store`; compact packet
  `{goal, entities, skill_file, approval_required}`.

### Orchestration flow (per turn)

Same 7-step flow as P2P; `verify()` enforces the R-PROD structural checks
listed under Guard-rails.

## Skills folder structure
agents/product/skills/
├── SKILL.md
├── README.md
├── MANIFEST.yaml
├── assets/
│ └── product-domain.md ← distilled from product.md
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
├── 05-catalogue/
│ ├── 05.1-product-create.md
│ └── 05.2-product-category.md
│
├── 06-pricing/
│ ├── 06.1-product-price.md
│ └── 06.2-product-promo.md
│
├── 07-sourcing/
│ ├── 07.1-supplier-product.md
│ └── 07.2-product-average-cost.md
│
└── 08-closure/
├── 08.1-product-discontinue.md
└── 08.2-product-archive.md

text

Each clause file carries YAML frontmatter (`skill_id`, `clause`, `domain:
product`, `operation_group`, `operation_type`, `primary_tables`,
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
| `catalogue` | `skills/05-catalogue/05.1-product-create.md` |
| `pricing` | `skills/06-pricing/06.1-product-price.md` |
| `sourcing` | `skills/07-sourcing/07.1-supplier-product.md` |
| `router` | `skills/SKILL.md` |

`approval_required` is true for `create_product`, `create_product_price`,
`create_product_promo`, `create_supplier_product`, `update_product_average_cost`,
`discontinue_product`, `archive_product`.

## Guard-rails (business rules)

**TODO-REVIEW** — no business rules are stated in `product.md`. Derive only the
following structural invariants and mark each `TODO-REVIEW`:

| Rule | Meaning | Source |
|------|---------|--------|
| R-PROD-001 | `product.product_type_id` must reference a valid `product_type`. | `TODO-REVIEW` |
| R-PROD-002 | `product_price.price` must be ≥ 0 for `PURCHASE`/`AVERAGE_COST` price types. | `TODO-REVIEW` |
| R-PROD-003 | `product_price_rule` and `product_promo` `from_date < thru_date` when both set. | `TODO-REVIEW` |
| R-PROD-004 | `supplier_product` must reference a `party_role` of `SUPPLIER`. | `TODO-REVIEW` |
| R-PROD-005 | `product_gl_account` must reference a `gl_account` from accounting. | `TODO-REVIEW` |
| R-PROD-IMM | Products in `PROD_DISCONTINUED` / `PROD_ARCHIVED` are read-only except via reversal. | common |
| R-PROD-000 | All writes require `approval_required=true`. | common |

Additional controls:

- Human confirmation (`interrupt_on` in `agent.py`) for `create_product_price`,
  `create_product_promo`, `update_product_average_cost`, `discontinue_product`,
  `archive_product`.
- Segregation of duties: product creation and price creation SHOULD use
  different logins.
- Any write that touches `product_gl_account` is a cross-domain write and must
  also honour accounting R-ACCT-001 (delegated via the `ledger` subagent or
  rejected).

## OFBiz services used

| Operation | Service(s) | MCP domain |
|-----------|-----------|------------|
| Catalogue | `createProduct`, `updateProduct`, `createProductCategory`, `addProductCategoryMember`, `createProdCatalog`, `addProdCatalogCategory` | product |
| Pricing | `createProductPrice`, `createProductPriceRule`, `createProductPromo`, `createProductPromoCode` | product |
| Sourcing | `createSupplierProduct`, `createVendorProduct`, `createProductAverageCost`, `createProductGlAccount` | product |
| Lookup | `performFind` | common |

## Ports and environment

| Component | Default |
|-----------|---------|
| Product agent | **8095** (`PORT`) |
| OFBiz MCP server | 8000, mounts `/mcp/product` |
| Frontend dev | 5173 |

Required at import: `REDIS_URL`, `QDRANT_URL`, `MCP_BASE_URL`. Per-domain
`.env.example` also declares `AGENT_POOL_SIZE`, `PROD_PRICE_TOLERANCE`.

## Deployment

```bash
docker build -f agents/product/Dockerfile_product -t ofbiz-product-agent .
docker run -p 8095:8095 --env-file agents/product/.env ofbiz-product-agent
Container runs python server.py, exposes :8095, health-checks /healthz.

Status / follow-ups
Input file is a table catalogue only. Before generating skill bodies,
author assets/product-domain.md from product.md + OFBiz service
definitions, and mark every invented rule TODO-REVIEW.

No test suite exists yet; mirror skills/testing/ofbiz-agents/ for unit
coverage of decide(), verify() and the R-PROD tool guard-rails.

Frontend still points at the O2C agent; add a domain switch to target :8095.