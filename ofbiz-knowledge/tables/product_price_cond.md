---
type: PostgreSQL Table
title: public.product_price_cond
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_price_cond
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_price_cond

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_price_rule_id` | character varying(20) | no |  | PK |  |
| `product_price_cond_seq_id` | character varying(20) | no |  | PK |  |
| `input_param_enum_id` | character varying(20) | yes |  | FK |  |
| `operator_enum_id` | character varying(20) | yes |  | FK |  |
| `cond_value` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `input_param_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `operator_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `product_price_rule_id` references [product_price_rule](/tables/product_price_rule.md) (`product_price_rule_id`)

# Examples

```sql
SELECT * FROM "public"."product_price_cond" LIMIT 10;
```
