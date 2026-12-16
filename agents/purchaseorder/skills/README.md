# OFBiz Procure-to-Pay (P2P) Skills — Index

Parent specification: **OFBiz-P2P-CS-1.0**

This directory is the P2P sibling of `agents/orders/skills/`. It uses P2P
vocabulary throughout (requisition, purchase order, goods receipt, vendor
invoice, debit memo) and does **not** reuse O2C file names.

## Loading order

1. `_shared/00-overview.md` → `_shared/05-compliance.md` (always).
2. Resolve intent via `MANIFEST.yaml`.
3. Load the operation-group folder matching the signal:

| Signal | Folder |
|--------|--------|
| Internal demand / requisition / approval | `05-requisition/` |
| Purchase order / convert / amend / cancel | `06-purchase-order/` |
| Goods receipt / GRN / RTV | `07-receiving/` |
| Vendor bill / 3-way match / debit memo | `08-payables/` |
| Close / archive a completed PO | `09-closure/` |

Each clause file is **independently executable** once `_shared/` is loaded.
The mandatory guard-rails are in `_shared/02-guard-rails.md` (R-P2P-001 …
R-P2P-011); the table/operation map is in `_shared/04-table-map.md`.

## Domain assets

- `assets/p2p-domain.md` — OFBiz tables, keys and relationships used by this
  specification, distilled from `ofbiz-knowledge/`.

## Relationship to the O2C spec

O2C and P2P share the OFBiz `order_header` / `order_item` tables but use
different `order_type_id` values (`SALES_ORDER` vs `PURCHASE_ORDER`) and
different role types (`BILL_TO_CUSTOMER` / `SHIP_TO_CUSTOMER` vs `SUPPLIER` /
`BILL_FROM_VENDOR`). P2P receipts live in `shipment_receipt`, and vendor
payables in `invoice` / `invoice_item` / `acctg_trans`.
