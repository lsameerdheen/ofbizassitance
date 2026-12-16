---
type: PostgreSQL Table
title: public.order_item_ship_grp_inv_res
description: OFBiz order table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_item_ship_grp_inv_res
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_item_ship_grp_inv_res

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `ship_group_seq_id` | character varying(20) | no |  | PK |  |
| `order_item_seq_id` | character varying(20) | no |  | PK |  |
| `inventory_item_id` | character varying(20) | no |  | PK |  |
| `reserve_order_enum_id` | character varying(20) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `quantity_not_available` | numeric(18,6) | yes |  |  |  |
| `reserved_datetime` | timestamp with time zone | yes |  |  |  |
| `created_datetime` | timestamp with time zone | yes |  |  |  |
| `promised_datetime` | timestamp with time zone | yes |  |  |  |
| `current_promised_date` | timestamp with time zone | yes |  |  |  |
| `priority` | character(1) | yes |  |  |  |
| `sequence_id` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)

# Examples

```sql
SELECT * FROM "public"."order_item_ship_grp_inv_res" LIMIT 10;
```
