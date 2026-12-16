---
type: PostgreSQL Table
title: public.return_item
description: OFBiz order table with 19 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/return_item
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.return_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `return_id` | character varying(20) | no |  | PK |  |
| `return_item_seq_id` | character varying(20) | no |  | PK |  |
| `return_reason_id` | character varying(20) | yes |  | FK |  |
| `return_type_id` | character varying(20) | yes |  | FK |  |
| `return_item_type_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `expected_item_status` | character varying(20) | yes |  | FK |  |
| `return_quantity` | numeric(18,6) | yes |  |  |  |
| `received_quantity` | numeric(18,6) | yes |  |  |  |
| `return_price` | numeric(18,2) | yes |  |  |  |
| `return_item_response_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `expected_item_status` references [status_item](/tables/status_item.md) (`status_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `return_reason_id` references [return_reason](/tables/return_reason.md) (`return_reason_id`)
* `return_item_response_id` references [return_item_response](/tables/return_item_response.md) (`return_item_response_id`)
* `return_id` references [return_header](/tables/return_header.md) (`return_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `return_item_type_id` references [return_item_type](/tables/return_item_type.md) (`return_item_type_id`)
* `return_type_id` references [return_type](/tables/return_type.md) (`return_type_id`)

# Referenced by

* [return_item_billing](/tables/return_item_billing.md) via `return_id, return_item_seq_id`
* [return_item_shipment](/tables/return_item_shipment.md) via `return_id, return_item_seq_id`
* [shipment_receipt](/tables/shipment_receipt.md) via `return_id, return_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."return_item" LIMIT 10;
```
