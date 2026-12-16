---
type: PostgreSQL Table
title: public.product_price_action
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_price_action
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_price_action

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_price_rule_id` | character varying(20) | no |  | PK |  |
| `product_price_action_seq_id` | character varying(20) | no |  | PK |  |
| `product_price_action_type_id` | character varying(20) | yes |  | FK |  |
| `amount` | numeric(18,6) | yes |  |  |  |
| `rate_code` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_price_rule_id` references [product_price_rule](/tables/product_price_rule.md) (`product_price_rule_id`)
* `product_price_action_type_id` references [product_price_action_type](/tables/product_price_action_type.md) (`product_price_action_type_id`)

# Referenced by

* [order_item_price_info](/tables/order_item_price_info.md) via `product_price_rule_id, product_price_action_seq_id`

# Examples

```sql
SELECT * FROM "public"."product_price_action" LIMIT 10;
```
