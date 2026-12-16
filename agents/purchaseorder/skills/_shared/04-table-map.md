---
skill_id: ofbiz-purchase-order-p2p.shared.table-map
parent_spec: OFBiz-P2P-CS-1.0
clauses: [10]
role: shared
status: informative
---

# Clause 10 — Table & Operation Map

| Operation | Clause | Skill file | Primary tables |
|-----------|--------|-----------|----------------|
| Create Purchase Requisition | 5.1 | `05-requisition/05.1-requisition-create.md` | requirement, requirement_status |
| Approve Requisition | 5.2 | `05-requisition/05.2-requisition-approve.md` | requirement, requirement_status, requirement_role |
| Convert Requisition → PO | 6.1 | `06-purchase-order/06.1-requisition-to-po.md` | requirement → order_header, order_item, order_role |
| Create Purchase Order | 6.2 | `06-purchase-order/06.2-po-create.md` | order_header, order_item, order_role, order_item_ship_group |
| Amend / Revise PO | 6.3 | `06-purchase-order/06.3-po-amend.md` | order_item, order_item_change |
| Cancel PO | 6.4 | `06-purchase-order/06.4-po-cancel.md` | order_item, order_header, order_status |
| Receive Goods (GR) | 7.1 | `07-receiving/07.1-goods-receipt.md` | shipment, shipment_item, shipment_receipt, shipment_receipt_role |
| Process Vendor Return (RTV) | 7.2 | `07-receiving/07.2-vendor-return.md` | shipment, shipment_item, shipment_receipt |
| Record Vendor Invoice | 8.1 | `08-payables/08.1-vendor-invoice.md` | invoice, invoice_item, invoice_role |
| 3-Way Match | 8.2 | `08-payables/08.2-three-way-match.md` | order_item, shipment_receipt, invoice_item |
| Issue Debit Memo | 8.3 | `08-payables/08.3-debit-memo.md` | invoice, invoice_item, acctg_trans |
| Close Order | 9.1 | `09-closure/09.1-po-close.md` | order_header, order_item, order_status |
| Archive Order | 9.2 | `09-closure/09.2-po-archive.md` | order_header, order_attribute, all P2P tables |

## Service map (informative)

| Operation | OFBiz service(s) | MCP domain |
|-----------|------------------|------------|
| Create requisition | `createRequirement`, `createRequirementStatus` | inventory |
| Approve requisition | `approveRequirement`, `createRequirementStatus` | inventory |
| Convert requisition | `updateRequirementsToOrdered` | inventory |
| Create PO | `createOrderHeader`, `appendOrderItem`, `addOrderRole`, `createOrderItemShipGroup` | order |
| Amend PO | `createOrderItemChange` | order |
| Cancel PO | `cancelOrderItem`, `cancelRemainingPurchaseOrderItems`, `changeOrderStatus` | order |
| Receive goods | `createShipment`, `createShipmentItem`, `createShipmentReceipt`, `quickReceivePurchaseOrder` | shipment, inventory |
| Vendor return | `createShipmentAndItemsForVendorReturn` | shipment |
| Vendor invoice | `createInvoice`, `createInvoiceItem`, `createInvoiceRole`, `setInvoiceStatus` | accounting |
| Debit memo | `createInvoice`, `createInvoiceItem`, `setInvoiceStatus` | accounting |
| Close PO | `completePurchaseOrder` | order |
| Archive PO | `createOrderAttribute` | order |
