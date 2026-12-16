---
type: PostgreSQL Table
title: public.order_adjustment_attribute
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_adjustment_attribute
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_adjustment_attribute

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_adjustment_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `attr_value` | character varying(255) | yes |  |  |  |
| `attr_description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_adjustment_id` references [order_adjustment](/tables/order_adjustment.md) (`order_adjustment_id`)

# Examples

```sql
SELECT * FROM "public"."order_adjustment_attribute" LIMIT 10;
```
