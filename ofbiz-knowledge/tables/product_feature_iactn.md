---
type: PostgreSQL Table
title: public.product_feature_iactn
description: OFBiz product table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_feature_iactn
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_feature_iactn

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_feature_id` | character varying(20) | no |  | PK |  |
| `product_feature_id_to` | character varying(20) | no |  | PK |  |
| `product_feature_iactn_type_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_feature_id_to` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_feature_iactn_type_id` references [product_feature_iactn_type](/tables/product_feature_iactn_type.md) (`product_feature_iactn_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_feature_iactn" LIMIT 10;
```
