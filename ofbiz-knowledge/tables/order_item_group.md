---
type: PostgreSQL Table
title: public.order_item_group
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_item_group
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_item_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `order_item_group_seq_id` | character varying(20) | no |  | PK |  |
| `parent_group_seq_id` | character varying(20) | yes |  | FK |  |
| `group_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `order_id, parent_group_seq_id` references [order_item_group](/tables/order_item_group.md) (`order_id, order_item_group_seq_id`)

# Referenced by

* [order_item](/tables/order_item.md) via `order_id, order_item_group_seq_id`
* [order_item_group](/tables/order_item_group.md) via `order_id, parent_group_seq_id`

# Examples

```sql
SELECT * FROM "public"."order_item_group" LIMIT 10;
```
