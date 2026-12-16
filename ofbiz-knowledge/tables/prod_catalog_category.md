---
type: PostgreSQL Table
title: public.prod_catalog_category
description: OFBiz product table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/prod_catalog_category
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.prod_catalog_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `prod_catalog_id` | character varying(20) | no |  | PK |  |
| `product_category_id` | character varying(20) | no |  | PK |  |
| `prod_catalog_category_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `prod_catalog_id` references [prod_catalog](/tables/prod_catalog.md) (`prod_catalog_id`)
* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `prod_catalog_category_type_id` references [prod_catalog_category_type](/tables/prod_catalog_category_type.md) (`prod_catalog_category_type_id`)

# Examples

```sql
SELECT * FROM "public"."prod_catalog_category" LIMIT 10;
```
