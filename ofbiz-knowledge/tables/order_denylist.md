---
type: PostgreSQL Table
title: public.order_denylist
description: OFBiz order table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_denylist
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_denylist

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `denylist_string` | character varying(255) | no |  | PK |  |
| `order_denylist_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_denylist_type_id` references [order_denylist_type](/tables/order_denylist_type.md) (`order_denylist_type_id`)

# Examples

```sql
SELECT * FROM "public"."order_denylist" LIMIT 10;
```
