---
type: PostgreSQL Table
title: public.product_promo_category
description: OFBiz product table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo_category
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_promo_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_id` | character varying(20) | no |  | PK |  |
| `product_promo_rule_id` | character varying(20) | no |  | PK |  |
| `product_promo_action_seq_id` | character varying(20) | no |  | PK |  |
| `product_promo_cond_seq_id` | character varying(20) | no |  | PK |  |
| `product_category_id` | character varying(20) | no |  | PK |  |
| `and_group_id` | character varying(20) | no |  | PK |  |
| `product_promo_appl_enum_id` | character varying(20) | yes |  | FK |  |
| `include_sub_categories` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_promo_appl_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `product_promo_id` references [product_promo](/tables/product_promo.md) (`product_promo_id`)

# Examples

```sql
SELECT * FROM "public"."product_promo_category" LIMIT 10;
```
