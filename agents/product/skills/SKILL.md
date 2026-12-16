---
name: ofbiz-product-domain
description: >
  OFBiz product domain skill set: product creation (master record + attributes),
  product categories and catalogues, product prices and price rules,
  promotions and promo codes, supplier / vendor product mapping, product
  average cost and product GL mapping, plus orchestrator-owned product
  discontinue / archive. Includes the R-PROD guard-rails (TODO-REVIEW) derived
  from OFBiz entity semantics.
---

# Product Domain Skills

## Overview

The Product domain manages what the ERP sells, prices and sources: the product
master record and its attributes, the categories and catalogues that organise
products, the prices and price rules that value them, the promotions that
discount them, the supplier / vendor mappings and average costs used for
procurement, and the GL account mapping used by accounting. The source document
(`docdev/product_domain.md` / `product.md`) is a **table catalogue only**: it
states no business rules, state machine or formulas, so every guard-rail below is
derived from OFBiz entity semantics and marked `TODO-REVIEW`.

### Ports

- **Port 8095** - Product agent (default)
- **Port 8000** - OFBiz MCP server, mounts `/mcp/catalog` and `/mcp/common`

### Routes

| Route | Owns |
|-------|------|
| `catalogue` | product master data, attributes, categories, catalogues |
| `pricing` | product prices, price rules, promotions, promo codes |
| `sourcing` | supplier / vendor product mapping, average cost, GL mapping |
| `router` | cross-cutting policy / guard-rail reference |

### Approval Required Ops

| # | Operation | Tool |
|---|-----------|------|
| 1 | create_product | `create_product` |
| 2 | create_product_price | `create_product_price` |
| 3 | create_product_promo | `create_product_promo` |
| 4 | create_supplier_product | `create_supplier_product` |
| 5 | update_product_average_cost | `update_product_average_cost` |
| 6 | discontinue_product | `discontinue_product` |
| 7 | archive_product | `archive_product` |

### Interrupt On Ops (`interrupt_on`)

| # | Tool | Reason |
|---|------|--------|
| 1 | `create_product_price` | changes the price a product is sold or bought at |
| 2 | `create_product_promo` | opens a discount campaign |
| 3 | `update_product_average_cost` | changes the cost the business carries |
| 4 | `discontinue_product` | stops the product from being sold |
| 5 | `archive_product` | retires a product's records |

`create_product` and `create_supplier_product` are approval-gated but not
interrupt-gated: they create a new record rather than change an existing
commercial value.

---

## Guard-Rails and Scope

All skills in this domain are subject to `_shared/02-guard-rails.md`. R-PROD-001 …
R-PROD-005 are **TODO-REVIEW** because the domain document states none; they are
derived only from OFBiz entity constraints. R-PROD-IMM and R-PROD-000 are
`common` rows.

| Rule | Meaning |
|------|---------|
| **R-PROD-001** | A `product_type_id` must reference a valid `product_type`. |
| **R-PROD-002** | A `PURCHASE` / `AVERAGE_COST` price must be `>= 0`. |
| **R-PROD-003** | `product_price_rule` and `product_promo` (stored on `product_promo_code`) `from_date` must be earlier than `thru_date`. |
| **R-PROD-004** | A `supplier_product` must reference a `party_role` of `SUPPLIER`. |
| **R-PROD-005** | A `product_gl_account` must reference a `gl_account`; the write is owned by accounting. |
| **R-PROD-IMM** | A product in `PROD_DISCONTINUED` / `PROD_ARCHIVED` is read-only except via the closure path. |
| **R-PROD-000** | Every listed approval action requires `approval_required=true`; the `interrupt_on` subset also needs explicit human confirmation. |

Two additional controls from the generation decisions:

| Id | Meaning |
|----|---------|
| **A-2** | `createProductGlAccount` is **rejected** (R-PROD-005): the tool, the `sourcing` subagent and `verify()` all refuse the cross-domain write and point at the accounting agent. |
| **A-3** | A re-price / average-cost change above `PROD_PRICE_TOLERANCE` (default 20%) is refused unless retried with `confirm_price_change=true` after an explicit human confirmation. |

---

## Subskills Structure

### Catalogue Clause: 05-catalogue/

- `05.1-product-create.md` - create a product and its attributes, update a
  product, read a product with its prices and sourcing (R-PROD-001).
- `05.2-product-category.md` - manage product categories, category membership,
  catalogues and catalogue membership (R-PROD-003).

### Pricing Clause: 06-pricing/

- `06.1-product-price.md` - create / re-price a product and define price rules
  (R-PROD-002, R-PROD-003, A-3).
- `06.2-product-promo.md` - create promotions and promo codes (R-PROD-003).

### Sourcing Clause: 07-sourcing/

- `07.1-supplier-product.md` - map a supplier / vendor to a product
  (R-PROD-004).
- `07.2-product-average-cost.md` - record a product average cost (A-3) and
  reject a product GL write (R-PROD-005, A-2).

### Closure Clause: 08-closure/ (orchestrator-owned)

- `08.1-product-discontinue.md` - discontinue a product.
- `08.2-product-archive.md` - archive a product's records.

---

## Service Substitutions

The domain document's services map to the generated server's **catalog** module
(which exposes product, catalog, price, promo, supplier-product, average-cost
and vendor-product services). The server has no `/mcp/product` mount, and two
service names differ from the document. Each substitution is repeated in the
relevant clause and in `assets/product-domain.md`.

| Original assumption | Workaround | Notes |
|---------------------|------------|-------|
| `/mcp/product` write mount | `/mcp/catalog` | The generated server mounts only the 13 real OFBiz modules; product services live in `catalog` (recorded deviation) |
| `addProductCategoryMember` | `addProductToCategory` | The catalog module exposes the latter name (same OFBiz service) |
| `addProdCatalogCategory` | `addProductCategoryToProdCatalog` | The catalog module exposes the latter name (same OFBiz service) |
| `product.status_id` / `product_status` table | `product_attribute` markers `PRODUCT_STATUS`, `DISCONTINUED=Y`, `ARCHIVED=Y` plus `sales_discontinuation_date` | The table catalogue has no product status table and no `status_id` (TODO-REVIEW) |
| `product_promo.from_date` / `thru_date` | window stored on `product_promo_code` | `product_promo` has no date columns (TODO-REVIEW) |
| `createProductPromoCode.promoCode` / `promoText` | `productPromoCodeId` is the redeemable code | The catalog service has no `promoCode`/`promoText` parameters |
| `createProductGlAccount` on the product mount | rejected with a pointer to the accounting agent | Cross-domain write owned by accounting (R-PROD-005, A-2); exposed on `/mcp/accounting` |
| in-place re-price / re-cost | a new `createProductPrice` / `createProductAverageCost` row with a new `from_date` | `from_date` is part of both keys |
| `deleteProduct` | `discontinue_product` then `archive_product` | There is no product delete service |

---

## State Machine

The domain document defines **no state machine** and the catalogue has no product
status table. The derived status catalogue and its terminal set are `TODO-REVIEW`
in `_shared/02-guard-rails.md` 4.2; the agent accepts `PROD_ENABLED`,
`PROD_DISCONTINUED` and `PROD_ARCHIVED` and refuses to write to a product in a
configured terminal status (R-PROD-IMM).

Closure is tracked with attribute markers:

```
PROD_ENABLED -> discontinue_product -> PROD_DISCONTINUED (+ DISCONTINUED=Y,
                                       sales_discontinuation_date)
             -> archive_product     -> PROD_ARCHIVED     (+ ARCHIVED=Y)
```

---

## Formula Definitions

The domain document states **no formulas** (`_shared/03-formulas.md` is
`TODO-REVIEW`). The tool layer performs no pricing computation. The only derived
values are structural: the status derivation (H-1), the price-change ratio against
`PROD_PRICE_TOLERANCE` (H-2), the date-window test (H-3) and the non-negative
price test (H-4).

---

## Skill Dependencies

- **Shared subskills**: `_shared/00-overview` ... `_shared/05-compliance`
- **Tools**: `tools/ofbiz_tools.py` (catalogue / pricing / sourcing / closure
  groups)
- **Memory**: `memorycompress.py` for ID compression (product, category,
  catalogue, price, promotion, supplier product)

---

## Testing

Test suites are located in `skills/testing/ofbiz-product/`:

```powershell
py -3 -m pytest skills/testing/ofbiz-product -v
```

The suite is created but has **not** been executed; see
`agents/product/GENERATION_REPORT.md`.
