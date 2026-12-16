---
type: PostgreSQL Table
title: public.product_feature_category
description: OFBiz product table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_feature_category
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_feature_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_feature_category_id` | character varying(20) | no |  | PK |  |
| `parent_category_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_category_id` references [product_feature_category](/tables/product_feature_category.md) (`product_feature_category_id`)

# Referenced by

* [product_feature](/tables/product_feature.md) via `product_feature_category_id`
* [product_feature_category](/tables/product_feature_category.md) via `parent_category_id`
* [product_feature_category_appl](/tables/product_feature_category_appl.md) via `product_feature_category_id`

# Examples

```sql
SELECT * FROM "public"."product_feature_category" LIMIT 10;
```
