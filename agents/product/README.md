# OFBiz Product Domain Agent

Sibling of `agents/orders` (O2C), `agents/purchaseorder` (P2P) and
`agents/party`. Same runtime shape — FastAPI surface, load-balanced worker pool,
Redis short-term checkpointer, Qdrant long-term store, Deep Agents subagents, and
an OFBiz MCP tool layer — but scoped to the **product** domain: products,
attributes, categories, catalogues, prices, promotions, supplier products,
average costs and product GL mappings.

```
ofbiz-agent-frontend ─► agents/product (FastAPI + LangGraph/Deep Agents)
                              │
                              ├─ tools/ofbiz_tools.py ─► ofbiz-mcp ─► OFBiz ERP
                              └─ skills/ (product clause specification)
```

## Lifecycle covered

| Clause | Operation | Subagent |
|--------|-----------|----------|
| 5.1 / 5.2 | Create / update a product and its attributes, categories & catalogues | `catalogue` |
| 6.1 / 6.2 | Product prices, price rules, promotions & promo codes | `pricing` |
| 7.1 / 7.2 | Supplier / vendor product mapping, average cost, GL mapping | `sourcing` |
| 8.1 / 8.2 | Discontinue a product, archive a product | orchestrator |

The source (`docdev/product_domain.md`) is a **table catalogue only**: it states
no business rules, state machine or formulas. Every `R-PROD-*` rule is derived
from OFBiz entity semantics and marked `TODO-REVIEW` until a domain expert signs
it off.

## Layout

```
agents/product/
├── server.py                # FastAPI: /auth /refresh /chat /healthz
├── agentworkflow.py         # auth/chat LangGraph + load-balanced agent pool
├── agent.py                 # orchestrator: route → subagent packet → verify
├── config.py                # env-driven settings
├── systemoneconnect.py      # Jev client
├── systemonedecition.py     # product routing policy, RouteDecision, verify()
├── memorycompress.py        # digest compression + memory tiers
├── productskills.py         # ProductSkillMiddleware (skill loader)
├── agent_builder.py         # Redis checkpointer + Qdrant store
├── subagents/               # catalogue, pricing, sourcing
├── tools/ofbiz_tools.py     # product tool groups over the OFBiz MCP server
├── skills/                  # product clause specification
│   ├── SKILL.md
│   ├── README.md
│   ├── MANIFEST.yaml
│   ├── assets/product-domain.md
│   ├── _shared/             # 00-overview … 05-compliance
│   ├── 05-catalogue/
│   ├── 06-pricing/
│   ├── 07-sourcing/
│   └── 08-closure/
├── Dockerfile_product
└── .env.example
```

## Running

```powershell
# from agents/product
py -3 server.py                 # PORT defaults to 8095
```

The OFBiz MCP server must be reachable; set `MCP_BASE_URL`
(default `http://localhost:8000`, tools are mounted at `/mcp/<domain>`).
Set `REDIS_URL`, `QDRANT_URL` and `MCP_BASE_URL` — `config.py` raises at import
without them.

## Ports

| Component | Default |
|-----------|---------|
| This agent | **8095** (`PORT`) |
| O2C agent | 8089 |
| Party agent | 8094 |
| OFBiz MCP server | 8000 (`/mcp/catalog`, `/mcp/common`) |
| Frontend dev | 5173 |

Always set `MCP_BASE_URL` explicitly end-to-end. Every product write —
`createProduct`, `updateProduct`, `createProductAttribute`,
`createProductCategory`, `addProductToCategory`, `createProdCatalog`,
`addProductCategoryToProdCatalog`, `createProductPrice`, `createProductPriceRule`,
`createProductPromo`, `createProductPromoCode`, `createSupplierProduct`,
`createVendorProduct`, `createProductAverageCost` — uses `/mcp/catalog`; the
generated server has no `/mcp/product` mount. Lookups use `/mcp/common`
(`performFind`).

`createProductGlAccount` is documented for the product domain (and is actually
exposed on `/mcp/accounting`) but is **rejected** by this agent (R-PROD-005,
A-2): product GL mapping is a cross-domain write owned by the accounting agent.

## API

| Route | Purpose |
|-------|---------|
| `POST /auth` | Exchange the OFBiz basic token for access/refresh tokens |
| `POST /refresh` | Refresh an expired access token |
| `POST /chat` | Run one product turn through the orchestrator pool |
| `GET /healthz` | Liveness probe |

`/chat` body: `{ "user_id": "...", "message": "...", "session_id": null }`
with `ofbiztoken` / `refreshtoken` headers. Thread key is
`user:<user_id>:product`; the Qdrant collection is `ofbiz_product_memories`.

## Guard-rails (R-PROD)

See `skills/_shared/02-guard-rails.md`. Summary (all `TODO-REVIEW` except
R-PROD-000):

| Rule | Meaning |
|------|---------|
| R-PROD-001 | A `product_type_id` must reference a valid `product_type` |
| R-PROD-002 | A `PURCHASE` / `AVERAGE_COST` price must be `>= 0` |
| R-PROD-003 | `from_date` must be earlier than `thru_date` when both are set |
| R-PROD-004 | A supplier product must reference a party with the `SUPPLIER` role |
| R-PROD-005 | A product GL mapping must reference a `gl_account`; the write is owned by accounting |
| R-PROD-IMM | A discontinued / archived product (`PROD_DISCONTINUED`, `PROD_ARCHIVED`) is read-only except closure |
| R-PROD-000 | Every listed approval action requires `approval_required=true` |

Two catalogue substitutions are documented in `skills/assets/product-domain.md`:

- `product` has **no** `status_id` column and there is no `product_status`
  table. Lifecycle status is derived from `product_attribute` markers
  (`PRODUCT_STATUS`, `DISCONTINUED=Y`, `ARCHIVED=Y`) plus
  `sales_discontinuation_date`. (TODO-REVIEW)
- `product_promo` has no date columns; a promotion's window lives on
  `product_promo_code`, so R-PROD-003 applies there and to
  `product_price_rule`. (TODO-REVIEW)

## Human approval

`agent.py` sets `interrupt_on` for `create_product_price`,
`create_product_promo`, `update_product_average_cost`, `discontinue_product`
and `archive_product`. `approval_required` is true for `create_product`,
`create_product_price`, `create_product_promo`, `create_supplier_product`,
`update_product_average_cost`, `discontinue_product` and `archive_product`.
Clauses 8.1 / 8.2 are orchestrator-owned: `_closure_gate` asks for the product
ID and explicit confirmation before `discontinue_product` / `archive_product`
run.

A-3: a re-price or average-cost change larger than `PROD_PRICE_TOLERANCE`
(default 20%) of the previous value is refused by the tool and by `verify()`
unless retried with `confirm_price_change=true` after an explicit human
confirmation.

## Tests

```powershell
py -3 -m pytest skills/testing/ofbiz-product -v
```

The offline suite covers `decide()`, `verify()`, the skills tree, the tool
groups/guard-rails and the memory digest. It needs no Redis, Qdrant, MCP server
or LLM. A gated live DeepEval run is available with `RUN_AGENT_EVALS=1`.

## Docker

```powershell
# from the repository root
docker build -f agents/product/Dockerfile_product -t ofbiz-product-agent .
docker run -p 8095:8095 --env-file agents/product/.env ofbiz-product-agent
```
