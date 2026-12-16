---
type: PostgreSQL Table
title: public.product_feature_category_appl
description: OFBiz product table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_feature_category_appl
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_feature_category_appl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_category_id` | character varying(20) | no |  | PK |  |
| `product_feature_category_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `product_feature_category_id` references [product_feature_category](/tables/product_feature_category.md) (`product_feature_category_id`)

# Examples

```sql
SELECT * FROM "public"."product_feature_category_appl" LIMIT 10;
```
