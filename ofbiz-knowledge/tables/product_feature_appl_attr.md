---
type: PostgreSQL Table
title: public.product_feature_appl_attr
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_feature_appl_attr
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_feature_appl_attr

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `product_feature_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `attr_value` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id, product_feature_id, from_date` references [product_feature_appl](/tables/product_feature_appl.md) (`product_id, product_feature_id, from_date`)
* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Examples

```sql
SELECT * FROM "public"."product_feature_appl_attr" LIMIT 10;
```
