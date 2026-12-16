---
skill_id: ofbiz-order-o2c.shared.terms
parent_spec: OFBiz-ORD-O2C-CS-1.0
clauses: [3]
role: shared
status: normative
---

# Clause 3 — Terms and Definitions

**3.1 `order_header`** — Master sales-order record with `status_id`
controlling lifecycle.

**3.2 `order_item`** — Line-level record; `quantity` MUST be positive except
for `RETURN` type.

**3.3 `ship group`** — A grouping of order items for a single facility/delivery;
MUST exist before inventory reservation.

**3.4 `reservation`** — A row in `order_item_ship_grp_inv_res` binding a
physical `inventory_item_id` to an order line.

**3.5 `returnable quantity`** — Original `order_item.quantity` minus
already-returned quantity.

**3.6 `terminal state`** — `ORDER_COMPLETED`, `ORDER_CANCELLED`,
`ITEM_COMPLETED`, `ITEM_CANCELLED`.