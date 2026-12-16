---
skill_id: ofbiz-purchase-order-p2p.shared.formulas
parent_spec: OFBiz-P2P-CS-1.0
clauses: [4.7]
role: shared
status: informative
---

# Clause 4.7 — Formula References

| Identifier | Formula |
|-----------|---------|
| F-1 | `line_subtotal = quantity * unit_price` |
| F-2 | `po_total = Σ order_item.line_subtotal` |
| F-3 | `received_quantity = Σ shipment_receipt.quantity_accepted` |
| F-4 | `open_quantity = ordered_quantity − received_quantity` |
| F-5 | `price_variance_pct = (invoice_unit_price − po_unit_price) / po_unit_price` |
| F-6 | `debit_max = min(invoice_amount, return_value + shortage_value + price_variance_value)` |
| F-7 | `match_ok ⇔ invoice_quantity ≤ received_quantity ∧ abs(price_variance_pct) ≤ price_tolerance` |
