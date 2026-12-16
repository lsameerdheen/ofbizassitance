---
type: PostgreSQL Table
title: public.order_adjustment_type
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_adjustment_type
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_adjustment_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_adjustment_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [order_adjustment_type](/tables/order_adjustment_type.md) (`order_adjustment_type_id`)

# Referenced by

* [order_adjustment](/tables/order_adjustment.md) via `order_adjustment_type_id`
* [order_adjustment_type](/tables/order_adjustment_type.md) via `parent_type_id`
* [order_adjustment_type_attr](/tables/order_adjustment_type_attr.md) via `order_adjustment_type_id`
* [product_promo_action](/tables/product_promo_action.md) via `order_adjustment_type_id`
* [quote_adjustment](/tables/quote_adjustment.md) via `quote_adjustment_type_id`

# Examples

```sql
SELECT * FROM "public"."order_adjustment_type" LIMIT 10;
```
