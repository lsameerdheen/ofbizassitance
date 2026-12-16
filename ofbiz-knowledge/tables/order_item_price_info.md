---
type: PostgreSQL Table
title: public.order_item_price_info
description: OFBiz order table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_item_price_info
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_item_price_info

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_item_price_info_id` | character varying(20) | no |  | PK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `product_price_rule_id` | character varying(20) | yes |  | FK |  |
| `product_price_action_seq_id` | character varying(20) | yes |  | FK |  |
| `modify_amount` | numeric(18,3) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `rate_code` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `product_price_rule_id, product_price_action_seq_id` references [product_price_action](/tables/product_price_action.md) (`product_price_rule_id, product_price_action_seq_id`)

# Examples

```sql
SELECT * FROM "public"."order_item_price_info" LIMIT 10;
```
