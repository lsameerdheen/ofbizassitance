---
skill_id: ofbiz-product.shared.overview
parent_spec: OFBiz-PRODUCT-CS-1.0
clauses: [1, 2]
role: shared
status: normative
---

# Product Domain Overview

## Domain Purpose

The Product domain manages what the ERP sells, prices and sources: the product
master record and its attributes, product categories and catalogues, product
prices and price rules, promotions and promo codes, supplier / vendor product
mappings, product average costs and product GL account mappings. The source
document (`docdev/product_domain.md` / `product.md`) is a **table catalogue
only**: it states no business rules, state machine or formulas, so every
guard-rail below is derived from OFBiz entity semantics and marked
`TODO-REVIEW`.

## Port Configuration

| Service | Port | Description |
|---------|------|-------------|
| Agent Server | 8095 | OFBiz Product agent |
| MCP Server | 8000 | FastMCP server; product writes live at `/mcp/catalog`, lookups at `/mcp/common` |
| Frontend dev | 5173 | Vite UI |

## Routes

| Route | Owns | Skill file |
|-------|------|-----------|
| `catalogue` | product master data, attributes, categories, catalogues | `05-catalogue/05.1-product-create.md` |
| `pricing` | product prices, price rules, promotions, promo codes | `06-pricing/06.1-product-price.md` |
| `sourcing` | supplier / vendor product mapping, average cost, GL mapping | `07-sourcing/07.1-supplier-product.md` |
| `router` | cross-cutting policy / guard-rail reference | `SKILL.md` |

Clauses 8.1 / 8.2 (discontinue / archive) are orchestrator-owned and use
`08-closure/08.1-product-discontinue.md` and
`08-closure/08.2-product-archive.md`.

## Core Services

### Catalogue (5.1, 5.2)
- `createProduct` — create the product master record
- `updateProduct` — update a product
- `createProductAttribute` — attach a product attribute
- `createProductCategory` — create a category
- `addProductToCategory` — put a product in a category
- `createProdCatalog` — create a catalogue
- `addProductCategoryToProdCatalog` — put a category in a catalogue
- `get_product` — read a product with attributes, categories, prices and sourcing

### Pricing (6.1, 6.2)
- `createProductPrice` — create or re-price a product
- `createProductPriceRule` — create a price rule
- `createProductPromo` — create a promotion
- `createProductPromoCode` — create a promotion code (carries the window)
- `get_product_price` — read a product's prices, rules and promotions

### Sourcing (7.1, 7.2)
- `createSupplierProduct` — link a supplier to a product
- `createVendorProduct` — link a vendor to a product
- `createProductAverageCost` — record a product average cost
- `createProductGlAccount` — **rejected** (R-PROD-005, A-2); owned by accounting
- `get_product_sourcing` — read suppliers, vendor products, average costs and GL

### Closure (8.1, 8.2)
- `discontinue_product` — `updateProduct(salesDiscontinuationDate)` +
  `product_attribute` markers `PRODUCT_STATUS=PROD_DISCONTINUED`, `DISCONTINUED=Y`
- `archive_product` — `product_attribute` markers `PRODUCT_STATUS=PROD_ARCHIVED`,
  `ARCHIVED=Y`

## Approval Gates

| Gate | Ops | Interrupt On |
|------|-----|--------------|
| writes | create_product, create_product_price, create_product_promo, create_supplier_product, update_product_average_cost, discontinue_product, archive_product | create_product_price, create_product_promo, update_product_average_cost, discontinue_product, archive_product |

## Rule IDs

- R-PROD-001 … R-PROD-005 — domain rules (all `TODO-REVIEW`)
- R-PROD-IMM — a discontinued / archived product is read-only
- R-PROD-000 — every listed approval action requires `approval_required=true`
  (`common`; see `02-guard-rails.md` for the exact list)

## Catalogue Substitutions (TODO-REVIEW)

- `product` has **no** `status_id` column and there is no `product_status` table.
  Lifecycle status is derived from `product_attribute` markers
  (`PRODUCT_STATUS`, `DISCONTINUED=Y`, `ARCHIVED=Y`) plus the
  `sales_discontinuation_date` column. This mirrors the party closure marker
  pattern.
- `product_promo` has no date columns; a promotion's validity window lives on
  `product_promo_code`, so R-PROD-003 applies there and to
  `product_price_rule`.
