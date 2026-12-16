---
type: PostgreSQL Table
title: public.work_effort_inv_res
description: OFBiz workeffort table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_inv_res
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_inv_res

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `inventory_item_id` | character varying(20) | no |  | PK |  |
| `wegs_product_id` | character varying(20) | no |  | PK |  |
| `reserve_order_enum_id` | character varying(20) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `quantity_not_available` | numeric(18,6) | yes |  |  |  |
| `reserved_datetime` | timestamp with time zone | yes |  |  |  |
| `created_datetime` | timestamp with time zone | yes |  |  |  |
| `promised_datetime` | timestamp with time zone | yes |  |  |  |
| `current_promised_date` | timestamp with time zone | yes |  |  |  |
| `sequence_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `wegs_product_id` references [product](/tables/product.md) (`product_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_inv_res" LIMIT 10;
```
