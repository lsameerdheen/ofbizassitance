---
type: PostgreSQL Table
title: public.good_identification
description: OFBiz product table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/good_identification
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.good_identification

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `good_identification_type_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `id_value` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id` references [product](/tables/product.md) (`product_id`)
* `good_identification_type_id` references [good_identification_type](/tables/good_identification_type.md) (`good_identification_type_id`)

# Examples

```sql
SELECT * FROM "public"."good_identification" LIMIT 10;
```
