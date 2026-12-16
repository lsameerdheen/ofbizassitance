---
type: PostgreSQL Table
title: public.product_promo_rule
description: OFBiz product table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo_rule
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_promo_rule

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_id` | character varying(20) | no |  | PK |  |
| `product_promo_rule_id` | character varying(20) | no |  | PK |  |
| `rule_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_promo_id` references [product_promo](/tables/product_promo.md) (`product_promo_id`)

# Referenced by

* [product_promo_action](/tables/product_promo_action.md) via `product_promo_id, product_promo_rule_id`
* [product_promo_cond](/tables/product_promo_cond.md) via `product_promo_id, product_promo_rule_id`

# Examples

```sql
SELECT * FROM "public"."product_promo_rule" LIMIT 10;
```
