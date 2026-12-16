---
type: PostgreSQL Table
title: public.product_group_order
description: OFBiz product table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_group_order
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_group_order

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `group_order_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `req_order_qty` | numeric(18,6) | yes |  |  |  |
| `sold_order_qty` | numeric(18,6) | yes |  |  |  |
| `job_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `job_id` references [job_sandbox](/tables/job_sandbox.md) (`job_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Referenced by

* [order_item_group_order](/tables/order_item_group_order.md) via `group_order_id`

# Examples

```sql
SELECT * FROM "public"."product_group_order" LIMIT 10;
```
