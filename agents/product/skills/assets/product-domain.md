# OFBiz product domain - distilled reference

Source: `docdev/product_domain.md` and the table catalogue
`ofbiz-knowledge/tables/product*.md` (products, categories, catalogues, prices,
promotions, supplier products, average costs, product GL accounts). **The source
is a table catalogue only** - it states no business operations, state machine,
formulas or rules. Everything marked `TODO-REVIEW` is derived from OFBiz entity
semantics and must be signed off by a domain expert before it is treated as
normative.

## 1. Business operations

| # | Clause | Operation | Tables | Subagent |
|---|--------|-----------|--------|----------|
| 1 | 5.1 | Create product + attributes | `product`, `product_attribute` | catalogue |
| 2 | 5.2 | Manage product categories & catalogues | `product_category`, `product_category_member`, `prod_catalog`, `prod_catalog_category` | catalogue |
| 3 | 6.1 | Manage pricing | `product_price`, `product_price_rule` | pricing |
| 4 | 6.2 | Manage promotions | `product_promo`, `product_promo_code` | pricing |
| 5 | 7.1 | Supplier / vendor product mapping | `supplier_product`, `vendor_product`, `party_role` | sourcing |
| 6 | 7.2 | Product average cost & GL account mapping | `product_average_cost`, `product_gl_account`, `gl_account` | sourcing |
| 7 | 8.1 | Close / discontinue product | `product`, `product_attribute` | orchestrator |
| 8 | 8.2 | Archive product | `product`, `product_attribute` | orchestrator |

Read-only lookup tables: `product_type`, `product_price_type`,
`product_price_purpose`, `product_average_cost_type`, `product_category_type`,
`prod_catalog_category_type`, `product_store_group`, `party_role`,
`product_role`, `gl_account`, `uom`, `geo`.

## 2. Routes and skills

| Route | `_SKILL_FOR` |
|-------|--------------|
| `catalogue` | `skills/05-catalogue/05.1-product-create.md` |
| `pricing` | `skills/06-pricing/06.1-product-price.md` |
| `sourcing` | `skills/07-sourcing/07.1-supplier-product.md` |
| `router` | `skills/SKILL.md` |

Clauses 8.1 / 8.2 are orchestrator-owned and map to
`skills/08-closure/08.1-product-discontinue.md` and
`skills/08-closure/08.2-product-archive.md`.

## 3. Approval / interrupt triggers

`approval_required` is true for `create_product`, `create_product_price`,
`create_product_promo`, `create_supplier_product`,
`update_product_average_cost`, `discontinue_product`, `archive_product`.
`interrupt_on` (human confirmation) covers `create_product_price`,
`create_product_promo`, `update_product_average_cost`, `discontinue_product`,
`archive_product`.

## 4. Guard-rails (all TODO-REVIEW unless marked common)

| Rule | Meaning | Source |
|------|---------|--------|
| R-PROD-001 | `product.product_type_id` must reference a valid `product_type`. | `TODO-REVIEW` |
| R-PROD-002 | `product_price.price` must be `>= 0` for `PURCHASE` / `AVERAGE_COST` price types. | `TODO-REVIEW` |
| R-PROD-003 | `product_price_rule` and `product_promo` `from_date < thru_date` when both set. | `TODO-REVIEW` |
| R-PROD-004 | `supplier_product` must reference a `party_role` of `SUPPLIER`. | `TODO-REVIEW` |
| R-PROD-005 | `product_gl_account` must reference a `gl_account` from accounting. | `TODO-REVIEW` |
| R-PROD-IMM | Products in `PROD_DISCONTINUED` / `PROD_ARCHIVED` are read-only except via the closure path. | common |
| R-PROD-000 | Every listed approval action (7 tools) requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. | common (`TODO-REVIEW` wording) |

Generation decisions:

| Id | Decision |
|----|----------|
| A-1 | R-PROD-000 reworded to the party-style approval sentence and kept `common`. |
| A-2 | `createProductGlAccount` is rejected by the tool, the `sourcing` subagent prompt and `verify()`; the request is routed to the accounting agent (R-ACCT-001). No `ledger` route, no cross-domain write. |
| A-3 | A re-price / average-cost change above `PROD_PRICE_TOLERANCE` (default 0.20) is refused unless retried with `confirm_price_change=true` after an explicit human confirmation. |

## 5. OFBiz services used and service substitutions

| Operation | Doc service(s) | Implemented service(s) / workaround |
|-----------|----------------|-------------------------------------|
| Catalogue | `createProduct`, `updateProduct`, `createProductCategory`, `addProductCategoryMember`, `createProdCatalog`, `addProdCatalogCategory` | All present in the **catalog** module (there is no `product` mount); the membership services are actually named `addProductToCategory` and `addProductCategoryToProdCatalog`. Attributes are written with `createProductAttribute` (undocumented but exposed) so Clause 5.1 can persist attributes in the same turn. |
| Pricing | `createProductPrice`, `createProductPriceRule`, `createProductPromo`, `createProductPromoCode` | All present in the **catalog** module. `product_price` is keyed by `from_date`, so a re-price is a new row. `product_promo` has no date columns: the window is stored on `product_promo_code` (TODO-REVIEW). |
| Sourcing | `createSupplierProduct`, `createVendorProduct`, `createProductAverageCost`, `createProductGlAccount` | The first three are in the **catalog** module; `createProductGlAccount` is exposed on **accounting** but is **rejected** by this agent (R-PROD-005, A-2). Average cost is written with `createProductAverageCost` (new `from_date` = new history row). |
| Supplier role | `createPartyRole` (party module) | Not called here. R-PROD-004 verifies the `SUPPLIER` role with a `/mcp/common` `performFind` on `PartyRole`; a missing role is rejected and handed to the party agent. |
| Status | none in the catalogue | There is **no** `product_status` table and no `product.status_id`. Clause 8.1 / 8.2 write `product_attribute` markers `PRODUCT_STATUS`, `DISCONTINUED=Y`, `ARCHIVED=Y`; the derived status is `PROD_ENABLED` / `PROD_DISCONTINUED` / `PROD_ARCHIVED` (TODO-REVIEW). |
| Lookup | `performFind` | `/mcp/common` `performFind` for every read and every guard-rail precondition check. |

## 6. Environment

| Key | Default | Notes |
|-----|---------|-------|
| `PORT` | 8095 | Product agent HTTP port |
| `AGENT_POOL_SIZE` | 1 | `LoadBalancedAgentPool` size |
| `REDIS_URL` / `QDRANT_URL` / `MCP_BASE_URL` | - | required at import |
| `QDRANT_COLLECTION` | `ofbiz_product_memories` | long-term store |
| `PRODUCT_TERMINAL_STATUSES` | `PROD_DISCONTINUED,PROD_ARCHIVED` | R-PROD-IMM terminal set (`TODO-REVIEW`) |
| `PROD_PRICE_TOLERANCE` | `0.20` | A-3 re-price / average-cost variance guard-rail (`TODO-REVIEW`) |
| `PROD_DEFAULT_CURRENCY` | `USD` | default `currencyUomId` |
| `PROD_DEFAULT_PRICE_PURPOSE` | `PURCHASE` | default `productPricePurposeId` |
| `PROD_DEFAULT_STORE_GROUP` | `_NA_` | default `productStoreGroupId` |
| `PROD_DEFAULT_AVG_COST_TYPE` | `AVERAGE_COST` | default `productAverageCostTypeId` |
| `MCP_SERVER_URL` | `http://localhost:8000/mcp` | harness tools (auth / health) |

## 7. Compliance notes

A promotion code can be tied to an email address or party
(`product_promo_code.require_email_or_party`); such records must be redacted in
logs and memory projections. Product GL mapping is accounting data and is not
written by this agent (R-PROD-005, A-2). Product creation and price creation
should use different logins. See `_shared/05-compliance.md`.
