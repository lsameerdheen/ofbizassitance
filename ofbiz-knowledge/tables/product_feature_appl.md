---
type: PostgreSQL Table
title: public.product_feature_appl
description: OFBiz product table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_feature_appl
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 61
---

# public.product_feature_appl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `product_feature_id` | character varying(20) | no |  | PK |  |
| `product_feature_appl_type_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `recurring_amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `product_feature_appl_type_id` references [product_feature_appl_type](/tables/product_feature_appl_type.md) (`product_feature_appl_type_id`)

# Referenced by

* [product_feature_appl_attr](/tables/product_feature_appl_attr.md) via `product_id, product_feature_id, from_date`

# Examples

```sql
SELECT * FROM "public"."product_feature_appl" LIMIT 10;
```
