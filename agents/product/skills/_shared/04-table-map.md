---
skill_id: ofbiz-product.shared.table-map
parent_spec: OFBiz-PRODUCT-CS-1.0
clauses: [4.8]
role: shared
status: informative
---

# Clause 4.8 — Table & Operation Map

| Operation | Clause | Skill file | Primary tables |
|-----------|--------|-----------|----------------|
| Create product + attributes | 5.1 | `05-catalogue/05.1-product-create.md` | product, product_attribute |
| Manage product categories & catalogues | 5.2 | `05-catalogue/05.2-product-category.md` | product_category, product_category_member, prod_catalog, prod_catalog_category |
| Manage pricing | 6.1 | `06-pricing/06.1-product-price.md` | product_price, product_price_rule |
| Manage promotions | 6.2 | `06-pricing/06.2-product-promo.md` | product_promo, product_promo_code |
| Supplier / vendor product mapping | 7.1 | `07-sourcing/07.1-supplier-product.md` | supplier_product, vendor_product, party_role |
| Product average cost & GL mapping | 7.2 | `07-sourcing/07.2-product-average-cost.md` | product_average_cost, product_gl_account, gl_account |
| Close / discontinue product | 8.1 | `08-closure/08.1-product-discontinue.md` | product, product_attribute |
| Archive product | 8.2 | `08-closure/08.2-product-archive.md` | product, product_attribute |

Read-only lookup tables: `product_type`, `product_price_type`,
`product_price_purpose`, `product_average_cost_type`, `product_category_type`,
`prod_catalog_category_type`, `product_store_group`, `party_role`,
`product_role`, `gl_account`, `uom`, `geo`. The table catalogue is the source
(`product.md`); the MCP product module exposes the corresponding services listed
in `assets/product-domain.md` §5.

**Note (TODO-REVIEW)** — There is no `product_status` table in the catalogue. The
`product` table's lifecycle status is derived from `product_attribute` markers;
`product` has no `status_id` column but does carry
`sales_discontinuation_date` / `support_discontinuation_date`.
