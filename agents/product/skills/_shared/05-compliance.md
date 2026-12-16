---
skill_id: ofbiz-product.shared.compliance
parent_spec: OFBiz-PRODUCT-CS-1.0
clauses: [9]
role: shared
status: normative
---

# Clause 9 — Compliance, Audit and Segregation of Duties

## 9.1 — Evidence retention

**9.1.1** Every state-changing skill SHALL leave retrievable evidence:

- the returned identifier (`product_id`, `product_category_id`,
  `prod_catalog_id`, `product_price_rule_id`, `product_promo_id`,
  `product_promo_code_id`, `party_id`, `facility_id`, `organization_party_id`);
- the values acted on (product type, price and price type, window, supplier,
  average cost);
- the applied rule identifiers (e.g. `R-PROD-002`, `R-PROD-003`, `A-3`).

**9.1.2** Evidence SHALL be JSON-serialisable and reproducible from OFBiz tables
without relying on chat history.

**9.1.3** A price, promotion, supplier mapping, average-cost or closure write
SHALL additionally record the human confirmation and the stated reason.

**9.1.4** `product_price` and `product_average_cost` history is keyed by
`from_date`; a new value SHOULD create a new row rather than overwrite history.

## 9.2 — Segregation of duties

**9.2.1** Product creation (Clause 5.1) and price creation (Clause 6.1) SHOULD be
performed by different user logins.

**9.2.2** Supplier mapping (Clause 7.1) and average-cost update (Clause 7.2)
SHOULD be performed by different user logins.

**9.2.3** Discontinue (Clause 8.1) and archive (Clause 8.2) SHALL each require
explicit human confirmation.

## 9.3 — Cross-domain boundary

**9.3.1** Product GL account mapping is accounting data. This agent SHALL NOT
write `product_gl_account` (R-PROD-005, A-2); the request is routed to the
accounting agent, which owns R-ACCT-001.

**9.3.2** Inventory quantities, facility stock and physical movements are owned by
the `facility_inventory` agent. This agent records product average cost but does
not change on-hand quantity.

**9.3.3** Supplier party master data (the `SUPPLIER` role) is owned by the party
agent. This agent only verifies the role exists (R-PROD-004).

## 9.4 — Personal data and promotions

**9.4.1** A promotion code can be tied to an email address or party
(`product_promo_code.require_email_or_party`). Such records SHALL be redacted in
logs and in the memory projection (`./memory/<thread_id>.md`); only identifiers
and statuses SHALL be retained.

**9.4.2** Promotions SHALL NOT be created for a discontinued or archived product
(R-PROD-IMM).

## 9.5 — No financial posting

**9.5.1** No clause in this specification posts to the GL, creates an invoice or
settles a payment. Product GL *account mapping* is referenced for accounting
only; the posting itself and the settlement are owned by accounting.
