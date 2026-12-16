---
skill_id: ofbiz-product.shared.guard-rails
parent_spec: OFBiz-PRODUCT-CS-1.0
clauses: [4.1, 4.2, 4.3, 4.4, 4.5, 4.6]
role: shared
status: normative
---

# Clause 4 — General Requirements (Guard-Rails)

> **TODO-REVIEW** — `product_domain.md` is a table catalogue and states no
> business rules. Every R-PROD-001 … R-PROD-005 rule in this file is **derived
> from OFBiz entity semantics** and MUST be signed off by a domain expert before
> it is treated as normative. The rule identifiers are stable; the semantics are
> provisional. R-PROD-IMM and R-PROD-000 are `common` rows: they restate the
> read-only and approval policy every domain agent uses.

## 4.1 — Service invocation

**4.1.1** Every state-changing skill SHALL be executed within a database
transaction (**[TX]**).

**4.1.2** Operations SHOULD be performed through OFBiz services
(`createProduct`, `updateProduct`, `createProductAttribute`,
`createProductCategory`, `addProductToCategory`, `createProdCatalog`,
`addProductCategoryToProdCatalog`, `createProductPrice`, `createProductPriceRule`,
`createProductPromo`, `createProductPromoCode`, `createSupplierProduct`,
`createVendorProduct`, `createProductAverageCost`, …) so that product and audit
side-effects are triggered.

**4.1.3** Direct writes SHALL be reserved for cases where no service equivalent
exists (the closure attribute markers) and MUST use the documented markers.

**4.1.4** The agent SHALL NOT fabricate an identifier. Every `product_id`,
`product_type_id`, `product_category_id`, `prod_catalog_id`,
`product_price_type_id`, `product_price_purpose_id`, `product_price_rule_id`,
`product_promo_id`, `product_promo_code_id`, `party_id`, `facility_id`,
`organization_party_id`, `gl_account_id`, `product_average_cost_type_id` used in a
state-changing call MUST come from the user, from memory, or from a prior read in
the same turn.

**4.1.5** All structural checks (product type, price sign, date window, supplier
role, GL reference) SHALL be computed by the tool layer, never by the language
model.

**4.1.6** There is no `deleteProduct` in the generated MCP module: a product is
retired with Clause 8.1 / 8.2 (discontinue, then archive), never deleted.

**4.1.7** `product_price` is keyed partly by `from_date`: a re-price SHALL be a
new `createProductPrice` row with a new `from_date`, not an in-place edit.

**4.1.8** Every product write goes to `/mcp/catalog`; lookups go through
`/mcp/common` `performFind`. There is no `/mcp/product` mount.

## 4.2 — Product status (TODO-REVIEW)

The domain document defines **no** status machine and the `product` table has
**no** `status_id` column. The agent derives status from attributes:

```
PROD_ENABLED ──► discontinue_product ──► PROD_DISCONTINUED
      │                                        │
      └────────► archive_product ──────────────┴──► PROD_ARCHIVED (terminal)
```

**4.2.1** The derived status SHALL be one of `PROD_ENABLED`,
`PROD_DISCONTINUED`, `PROD_ARCHIVED`. An unknown marker SHALL be treated as
`PROD_ENABLED`. The set is `TODO-REVIEW`.

**4.2.2** The derived status is computed as: `ARCHIVED=Y` attribute →
`PROD_ARCHIVED`; otherwise `DISCONTINUED=Y` attribute → `PROD_DISCONTINUED`;
otherwise `PRODUCT_STATUS` when it is a known status; otherwise `PROD_ENABLED`.

**4.2.3** A status in `PRODUCT_TERMINAL_STATUSES` is terminal and read-only: a
product SHALL NOT move out of it (R-PROD-IMM). The terminal set is
`TODO-REVIEW`; `PRODUCT_TERMINAL_STATUSES` is the configuration key.

**4.2.4** A transition not expressible in the catalogue SHALL be rejected rather
than guessed.

## 4.3 — Closure markers (normative)

**4.3.1** Discontinue and archive SHALL use `product_attribute` rows
`PRODUCT_STATUS=PROD_DISCONTINUED` + `DISCONTINUED=Y` (8.1) and
`PRODUCT_STATUS=PROD_ARCHIVED` + `ARCHIVED=Y` (8.2), because there is no
`product_status` table and no product close/archive service.

**4.3.2** Discontinue (8.1) SHOULD also set `sales_discontinuation_date` and
`support_discontinuation_date` through `updateProduct`.

**4.3.3** A product SHALL only be archived when it is discontinued first (or an
explicit `DISCONTINUED=Y` marker is present).

**4.3.4** An archived product is read-only: writes to it SHALL be rejected
except the closure path (R-PROD-IMM).

## 4.4 — Business rules

| Clause | Rule |
|--------|------|
| **4.4.1 (R-PROD-001)** | `product.product_type_id` SHALL reference a valid `product_type`. `TODO-REVIEW`. |
| **4.4.2 (R-PROD-002)** | `product_price.price` SHALL be `>= 0` for `PURCHASE` and `AVERAGE_COST` price types. `TODO-REVIEW`. |
| **4.4.3 (R-PROD-003)** | `product_price_rule` and `product_promo` (stored on `product_promo_code`) SHALL have `from_date < thru_date` when both are set. `TODO-REVIEW`. |
| **4.4.4 (R-PROD-004)** | `supplier_product` SHALL reference a `party_role` of `SUPPLIER`. `TODO-REVIEW`. |
| **4.4.5 (R-PROD-005)** | `product_gl_account` SHALL reference a `gl_account` from accounting. `TODO-REVIEW`. |
| **4.4.6 (R-PROD-IMM)** | A product in `PROD_DISCONTINUED` / `PROD_ARCHIVED` is read-only except via the closure path. `common`. |
| **4.4.7 (R-PROD-000)** | Every listed approval action (`create_product`, `create_product_price`, `create_product_promo`, `create_supplier_product`, `update_product_average_cost`, `discontinue_product`, `archive_product`) SHALL carry `approval_required=true`; the `interrupt_on` subset (`create_product_price`, `create_product_promo`, `update_product_average_cost`, `discontinue_product`, `archive_product`) also requires explicit human confirmation before execution. `common`. |

## 4.5 — Segregation of duties and approval (normative)

**4.5.1** Product creation (Clause 5.1) and price creation (Clause 6.1) SHOULD
use different user logins.

**4.5.2** Supplier mapping (Clause 7.1) and average-cost update (Clause 7.2)
SHOULD use different user logins.

**4.5.3** Discontinue (Clause 8.1) and archive (Clause 8.2) SHALL each require
explicit human confirmation (`interrupt_on`).

## 4.6 — Cross-domain and variance controls

**4.6.1 (A-2, R-PROD-005)** A product GL mapping is a cross-domain write owned
by the accounting agent (R-ACCT-001). `createProductGlAccount` is documented for
the product domain (and is exposed on `/mcp/accounting`) but this agent
**rejects** it: the tool raises, the `sourcing`
subagent is instructed not to attempt it, and `verify()` treats a
`product_gl_account` reply as a violation. There is no `ledger` route and no
cross-domain write. `TODO-REVIEW`.

**4.6.2 (A-3)** A re-price or average-cost change larger than
`PROD_PRICE_TOLERANCE` (default 20%) of the previous value SHALL be refused by
the tool and by `verify()` unless retried with `confirm_price_change=true` after
an explicit human confirmation. `TODO-REVIEW`.
