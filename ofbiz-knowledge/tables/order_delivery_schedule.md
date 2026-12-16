---
type: PostgreSQL Table
title: public.order_delivery_schedule
description: OFBiz order table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_delivery_schedule
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_delivery_schedule

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `order_item_seq_id` | character varying(20) | no |  | PK |  |
| `estimated_ready_date` | timestamp with time zone | yes |  |  |  |
| `cartons` | numeric(20,0) | yes |  |  |  |
| `skids_pallets` | numeric(20,0) | yes |  |  |  |
| `units_pieces` | numeric(18,6) | yes |  |  |  |
| `total_cubic_size` | numeric(18,6) | yes |  |  |  |
| `total_cubic_uom_id` | character varying(20) | yes |  | FK |  |
| `total_weight` | numeric(18,6) | yes |  |  |  |
| `total_weight_uom_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `total_cubic_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `total_weight_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Examples

```sql
SELECT * FROM "public"."order_delivery_schedule" LIMIT 10;
```
