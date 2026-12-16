---
type: PostgreSQL Table
title: public.shipment_receipt
description: OFBiz shipment table with 20 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_receipt
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_receipt

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `receipt_id` | character varying(20) | no |  | PK |  |
| `inventory_item_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `shipment_id` | character varying(20) | yes |  | FK |  |
| `shipment_item_seq_id` | character varying(20) | yes |  |  |  |
| `shipment_package_seq_id` | character varying(20) | yes |  | FK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `return_id` | character varying(20) | yes |  | FK |  |
| `return_item_seq_id` | character varying(20) | yes |  | FK |  |
| `rejection_id` | character varying(20) | yes |  | FK |  |
| `received_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `datetime_received` | timestamp with time zone | yes |  |  |  |
| `item_description` | character varying(255) | yes |  |  |  |
| `quantity_accepted` | numeric(18,6) | yes |  |  |  |
| `quantity_rejected` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `rejection_id` references [rejection_reason](/tables/rejection_reason.md) (`rejection_id`)
* `return_id, return_item_seq_id` references [return_item](/tables/return_item.md) (`return_id, return_item_seq_id`)
* `shipment_id, shipment_package_seq_id` references [shipment_package](/tables/shipment_package.md) (`shipment_id, shipment_package_seq_id`)
* `received_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `receipt_id`
* [inventory_item_detail](/tables/inventory_item_detail.md) via `receipt_id`
* [order_item_billing](/tables/order_item_billing.md) via `shipment_receipt_id`
* [return_item_billing](/tables/return_item_billing.md) via `shipment_receipt_id`
* [shipment_receipt_role](/tables/shipment_receipt_role.md) via `receipt_id`

# Examples

```sql
SELECT * FROM "public"."shipment_receipt" LIMIT 10;
```
