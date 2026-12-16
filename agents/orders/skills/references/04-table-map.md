---
skill_id: ofbiz-order-o2c.shared.table-map
parent_spec: OFBiz-ORD-O2C-CS-1.0
clauses: [10]
role: shared
status: informative
---

# Clause 10 — Table & Operation Map

| Operation | Clause | Skill file | Primary tables |
|-----------|--------|-----------|----------------|
| Create Quote | 5.1 | `05-quote/05.1-quote-create.md` | quote, quote_item, quote_role |
| Convert Quote → Order | 5.2 | `05-quote/05.2-quote-convert.md` | quote → order_header, order_item |
| Create Sales Order | 6.1 | `06-order-lifecycle/06.1-order-create.md` | order_header, order_item, order_item_ship_group |
| Approve Order | 6.2 | `06-order-lifecycle/06.2-order-approve.md` | order_header, order_role |
| Hold / Release | 6.3 | `06-order-lifecycle/06.3-order-hold-release.md` | order_header, order_status |
| Amend Order | 6.4 | `06-order-lifecycle/06.4-order-amend.md` | order_item, order_item_change |
| Cancel Order | 6.5 | `06-order-lifecycle/06.5-order-cancel.md` | order_item, order_header |
| Allocate Inventory | 7.1 | `07-fulfilment/07.1-inventory-allocate.md` | order_item_ship_grp_inv_res |
| Create Pick List | 7.2 | `07-fulfilment/07.2-picklist-create.md` | Picklist entities, order_item_ship_group |
| Confirm Picking | 7.3 | `07-fulfilment/07.3-picking-confirm.md` | Picklist entities |
| Create Pack Slip | 7.4 | `07-fulfilment/07.4-packslip-create.md` | Shipment entities |
| Ship Order | 7.5 | `07-fulfilment/07.5-order-ship.md` | ItemIssuance, order_item_ship_grp_inv_res |
| Generate Invoice | 8.1 | `08-invoicing-returns/08.1-invoice-generate.md` | invoice, payment_application |
| Process Return | 8.2 | `08-invoicing-returns/08.2-return-process.md` | return_header, return_item |
| Issue Credit Memo | 8.3 | `08-invoicing-returns/08.3-creditmemo-issue.md` | return_item_response, payment_application |
| Close Order | 9.1 | `09-closure/09.1-order-close.md` | order_header, order_item |
| Archive Order | 9.2 | `09-closure/09.2-order-archive.md` | all order-domain tables |