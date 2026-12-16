---
type: PostgreSQL Table
title: public.product_feature_data_resource
description: OFBiz product table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_feature_data_resource
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_feature_data_resource

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `data_resource_id` | character varying(20) | no |  | PK |  |
| `product_feature_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `data_resource_id` references [data_resource](/tables/data_resource.md) (`data_resource_id`)
* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)

# Examples

```sql
SELECT * FROM "public"."product_feature_data_resource" LIMIT 10;
```
