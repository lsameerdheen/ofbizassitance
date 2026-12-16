---
skill_id: ofbiz-order-o2c.shared.formulas
parent_spec: OFBiz-ORD-O2C-CS-1.0
clauses: [4.5]
role: shared
status: informative
---

# Clause 4.5 — Formula References

| Identifier | Formula |
|-----------|---------|
| F-1 | `line_subtotal = quantity * unit_price` |
| F-2 | `order_grand_total = order_subtotal + order_shipping + order_tax_total` |
| F-3 | `outstanding = grand_total − Σ payment_application.amount_applied` |
| F-4 | `ship_group_total = Σ order_item.quantity in group * unit_price` |