---
type: PostgreSQL Table
title: public.product_manufacturing_rule
description: OFBiz product table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_manufacturing_rule
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_manufacturing_rule

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `rule_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `product_id_for` | character varying(20) | yes |  | FK |  |
| `product_id_in` | character varying(20) | yes |  | FK |  |
| `rule_seq_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `product_id_in_subst` | character varying(20) | yes |  | FK |  |
| `product_feature` | character varying(20) | yes |  | FK |  |
| `rule_operator` | character varying(20) | yes |  |  |  |
| `quantity` | double precision | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_feature` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_id_for` references [product](/tables/product.md) (`product_id`)
* `product_id_in` references [product](/tables/product.md) (`product_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `product_id_in_subst` references [product](/tables/product.md) (`product_id`)

# Examples

```sql
SELECT * FROM "public"."product_manufacturing_rule" LIMIT 10;
```
