---
skill_id: ofbiz-purchase-order-p2p.shared.terms
parent_spec: OFBiz-P2P-CS-1.0
clauses: [3]
role: shared
status: normative
---

# Clause 3 — Terms and Definitions

**3.1 `requirement`** — The OFBiz record for internal demand (a purchase
requisition). `status_id` controls whether it may be sourced.

**3.2 `purchase order`** — An `order_header` row with
`order_type_id = 'PURCHASE_ORDER'`. It is the legally binding commitment to a
supplier.

**3.3 `order_item`** — A PO line. For P2P, `quantity` MUST be positive and
`unit_price` MUST NOT be negative.

**3.4 `order_role`** — Party links on the PO. P2P requires `SUPPLIER` and
`BILL_FROM_VENDOR` roles before approval (R-P2P-009).

**3.5 `order_item_ship_group`** — The delivery grouping. For P2P it carries
`supplier_party_id` / `vendor_party_id` and the receiving `facility_id`.

**3.6 `shipment_receipt`** — The goods-receipt line. `quantity_accepted` is
the quantity that entered inventory; `quantity_rejected` is the quantity that
was refused.

**3.7 `received quantity`** — `Σ shipment_receipt.quantity_accepted` for a PO
line.

**3.8 `open quantity`** — `ordered quantity − received quantity` (F-4).

**3.9 `vendor invoice` / `bill`** — An `invoice` row with
`invoice_type_id = 'PURCHASE_INVOICE'`. The vendor is `party_id_from`; the
buying organization is `party_id`.

**3.10 `3-way match`** — The reconciliation of purchase order, goods receipt
and vendor invoice before the invoice is released for payment (Clause 8.2).

**3.11 `debit memo`** — An `invoice` row with
`invoice_type_id = 'PURCH_RTN_INVOICE'` that reduces the amount owed to a
vendor (Clause 8.3).

**3.12 `RTV`** — Return to Vendor: a shipment of rejected goods from the
buying organization back to the supplier.

**3.13 `terminal state`** — `ORDER_COMPLETED`, `ORDER_CANCELLED`,
`ITEM_COMPLETED`, `ITEM_CANCELLED`, `REQ_CLOSED`, `INVOICE_PAID`.
