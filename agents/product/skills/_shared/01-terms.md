---
skill_id: ofbiz-product.shared.terms
parent_spec: OFBiz-PRODUCT-CS-1.0
clauses: [3]
role: shared
status: normative
---

# Clause 3 — Terms and Definitions

**3.1 `product`** — A `product` row. `product_type_id` selects the kind of
product (`FINISHED_GOOD`, `RAW_MATERIAL`, `SERVICE`, …) and must exist in
`product_type` (R-PROD-001). The table has no `status_id`; lifecycle status is
derived from `product_attribute` markers and `sales_discontinuation_date`
(Clause 3.13).

**3.2 `product attribute`** — A `product_attribute` row (`attr_name`,
`attr_value`). The closure markers are `PRODUCT_STATUS`, `DISCONTINUED=Y` and
`ARCHIVED=Y` (Clauses 8.1 / 8.2).

**3.3 `product type`** — A `product_type` row. A product's `product_type_id`
must reference one (R-PROD-001).

**3.4 `product category`** — A `product_category` row with an optional
`primary_parent_category_id`, forming a category tree.

**3.5 `product category member`** — A `product_category_member` row attaching a
`product_id` to a `product_category_id`, scoped by `from_date` / `thru_date`.

**3.6 `prod catalog`** — A `prod_catalog` row (a sales catalogue). Categories
join it through `prod_catalog_category`.

**3.7 `product price`** — A `product_price` row keyed by `product_id`,
`product_price_type_id`, `product_price_purpose_id`, `currency_uom_id`,
`product_store_group_id` and `from_date`, carrying `price`, `thru_date` and the
tax fields. `from_date` is part of the key; a new `from_date` creates a price
history row. A `PURCHASE` / `AVERAGE_COST` price must be `>= 0` (R-PROD-002).

**3.8 `product price type`** — A `product_price_type` row (e.g. `LIST_PRICE`,
`PURCHASE`, `AVERAGE_COST`). Negative prices are rejected for `PURCHASE` and
`AVERAGE_COST` (R-PROD-002).

**3.9 `product price purpose`** — A `product_price_purpose` row (e.g.
`PURCHASE`). The agent's default is `PROD_DEFAULT_PRICE_PURPOSE`.

**3.10 `product price rule`** — A `product_price_rule` row carrying
`rule_name`, `is_sale` and a `from_date` / `thru_date` window (R-PROD-003).

**3.11 `product promo`** — A `product_promo` row carrying `promo_name`,
`promo_text`, use limits and bill-back data. It has no date columns; the window
lives on `product_promo_code` (Clause 3.12).

**3.12 `product promo code`** — A `product_promo_code` row attaching a
customer-facing code to a `product_promo_id`, carrying `from_date` / `thru_date`
(R-PROD-003) and per-code use limits.

**3.13 `product status`** — Derived, not stored: `PROD_ENABLED` (default),
`PROD_DISCONTINUED` after Clause 8.1, `PROD_ARCHIVED` after Clause 8.2. A status
in `PRODUCT_TERMINAL_STATUSES` is terminal and read-only (R-PROD-IMM,
`TODO-REVIEW`).

**3.14 `supplier product`** — A `supplier_product` row linking a `party_id`
(supplier) to a `product_id`, carrying currency, minimum order quantity, lead
time, `supplier_rating_type_id` and `supplier_pref_order_id`. The party must
carry a `SUPPLIER` party role (R-PROD-004).

**3.15 `vendor product`** — A `vendor_product` row linking a `product_id` to a
`vendor_party_id` and `product_store_group_id`. The vendor party must carry a
`SUPPLIER` role (R-PROD-004).

**3.16 `product average cost`** — A `product_average_cost` row keyed by
`product_id`, `organization_party_id`, `facility_id`,
`product_average_cost_type_id` and `from_date`, carrying `average_cost`. A new
`from_date` creates a history row.

**3.17 `product GL account`** — A `product_gl_account` row linking a product to
a `gl_account_id` and `gl_account_type_id`. The GL account is owned by
accounting; the mapping is a cross-domain write (R-PROD-005, A-2).

**3.18 `terminal status`** — Any status in the configured
`PRODUCT_TERMINAL_STATUSES` set (`PROD_DISCONTINUED`, `PROD_ARCHIVED`). The set is
`TODO-REVIEW`: the domain document states no terminal statuses.
