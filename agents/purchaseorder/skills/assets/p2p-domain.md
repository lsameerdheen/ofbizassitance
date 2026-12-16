---
type: OFBiz Domain
title: OFBiz procure-to-pay domain
description: purchase requisitions, purchase orders, goods receipts, vendor returns, vendor invoices and accounting transactions
tags: [ofbiz, domain, purchaseorder, p2p, procurement, payables]
source: ofbiz-knowledge/tables
---

# OFBiz Procure-to-Pay domain assets

Distilled from `ofbiz-knowledge/tables/`. Only the entities and columns the P2P
clauses depend on are listed.

## 1. Requisition (internal demand)

### `requirement` (PK `requirement_id`)

| Column | Notes |
|--------|-------|
| `requirement_id` | PK |
| `requirement_type_id` | `PRODUCT_REQUIREMENT` for goods |
| `product_id` | FK to `product`, nullable for services |
| `quantity` | `numeric(18,6)` — MUST be > 0 (R-P2P-001) |
| `status_id` | `REQ_CREATED` → `REQ_APPROVED` → `REQ_ORDERED` → `REQ_CLOSED` |
| `facility_id` / `facility_id_to` | source / destination facility |
| `required_by_date` / `requirement_start_date` | demand dates |
| `estimated_budget` | planning value only |
| `description` / `reason` | human justification |
| `created_by_user_login` | requester |

### `requirement_status` (PK `requirement_id`, `status_id`)

Audit trail of requisition transitions:
`requirement_id`, `status_id`, `status_date`, `change_by_user_login_id`.

### `requirement_role`

Requester / approver links. Approval requires a role with
`role_type_id ∈ {REQ_APPROVER, BILL_FROM_VENDOR}` as configured.

## 2. Purchase order

### `order_header` (PK `order_id`)

| Column | Notes |
|--------|-------|
| `order_id` | PK |
| `order_type_id` | `PURCHASE_ORDER` for P2P |
| `status_id` | see Clause 4.3 |
| `currency_uom` | ISO currency |
| `origin_facility_id` | receiving facility for direct POs |
| `external_id` | carries the source `requirement_id` |
| `grand_total` | F-2 |
| `order_date` / `entry_date` | commitment dates |

### `order_item` (PK `order_id`, `order_item_seq_id`)

`product_id`, `quantity` (> 0), `unit_price` (≥ 0), `item_description`,
`status_id` (`ITEM_CREATED` → `ITEM_APPROVED` → `ITEM_PROCESSING` →
`ITEM_COMPLETED` | `ITEM_CANCELLED`), `order_item_type_id`.

### `order_role` (PK `order_id`, `party_id`, `role_type_id`)

P2P requires:
- `SUPPLIER` — the vendor that fulfils the PO;
- `BILL_FROM_VENDOR` — the party that issues the invoice (R-P2P-009).

### `order_item_ship_group` (PK `order_id`, `ship_group_seq_id`)

`supplier_party_id` / `vendor_party_id`, `facility_id`, `ship_by_date`,
`estimated_delivery_date`, `shipment_method_type_id`.

### `order_item_change` (PK `order_item_change_id`)

Amendment audit: `order_id`, `order_item_seq_id`, `change_type_enum_id`
(`ITEM_PRICE`, `ITEM_QUANTITY`, `DEL_DATE`), `quantity`, `unit_price`,
`change_datetime`, `change_comments`.

### `order_status` (PK `order_id`, `status_id`, `status_datetime`)

Runtime status history; written by `changeOrderStatus`.

## 3. Receiving

### `shipment` (PK `shipment_id`)

`shipment_type_id` (`PURCHASE_SHIPMENT` inbound, `PURCHASE_RETURN` for RTV),
`status_id`, `primary_order_id`, `origin_facility_id`,
`destination_facility_id`, `party_id_from`, `party_id_to`.

### `shipment_item` (PK `shipment_id`, `shipment_item_seq_id`)

`product_id`, `quantity`, links the shipment to the received goods.

### `shipment_receipt` (PK `receipt_id`)

The goods-receipt line (GRN):

| Column | Notes |
|--------|-------|
| `receipt_id` | PK |
| `shipment_id` | inbound shipment |
| `order_id` / `order_item_seq_id` | PO reference |
| `product_id` | SKU received |
| `quantity_accepted` | entered inventory — F-3 |
| `quantity_rejected` | refused / to be returned |
| `datetime_received` | receipt timestamp |
| `received_by_user_login_id` | operator |

### `shipment_receipt_role` (PK `receipt_id`, `party_id`, `role_type_id`)

Who performed or witnessed the receipt.

## 4. Vendor payables

### `invoice` (PK `invoice_id`)

| Column | Notes |
|--------|-------|
| `invoice_type_id` | `PURCHASE_INVOICE`, `PURCH_RTN_INVOICE` (debit memo) |
| `party_id_from` | vendor / supplier |
| `party_id` | buying organization |
| `status_id` | see Clause 4.5 |
| `invoice_date` / `due_date` / `paid_date` | payment dates |
| `reference_number` | vendor document number |
| `currency_uom_id` | ISO currency |

### `invoice_item` (PK `invoice_id`, `invoice_item_seq_id`)

`product_id`, `quantity`, `amount`, `invoice_item_type_id`,
`description`. Debit memos carry negative `amount` rows.

### `invoice_role` (PK `invoice_id`, `party_id`, `role_type_id`)

`BILL_FROM_VENDOR` links the invoice to the supplier.

### `acctg_trans`

`acctg_trans_type_id`, `invoice_id`, `payment_id`, `party_id`, `role_type_id`,
`transaction_date`, `is_posted`. `createAcctgTransForPurchaseInvoice` writes
the AP entry; P2P stops before payment.

## 5. Supplier sourcing

### `supplier_product` (PK `product_id`, `party_id`, `available_from_date`)

`last_price`, `shipping_price`, `currency_uom_id`, `minimum_order_quantity`,
`order_qty_increments`, `standard_lead_time_days`, `supplier_pref_order_id`.
Used to validate vendor eligibility and expected price before a PO is created.

## 6. Key relationships

```
requirement 1 ──< requirement_status
requirement 1 ──0..1 order_header          (via order_header.external_id)
order_header 1 ──< order_item
order_header 1 ──< order_role   (SUPPLIER, BILL_FROM_VENDOR)
order_header 1 ──< order_item_ship_group
order_item   1 ──< order_item_change
order_item   1 ──< shipment_receipt        (order_id + order_item_seq_id)
shipment     1 ──< shipment_item
shipment     1 ──< shipment_receipt
shipment_receipt 1 ──< shipment_receipt_role
order_header 1 ──< invoice (indirect, via invoice_item / PO reference)
invoice      1 ──< invoice_item
invoice      1 ──< invoice_role (BILL_FROM_VENDOR)
invoice      1 ──< acctg_trans
```
