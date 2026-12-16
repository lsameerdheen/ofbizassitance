---
type: PostgreSQL Table
title: public.prod_catalog_category_type
description: OFBiz product table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/prod_catalog_category_type
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.prod_catalog_category_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `prod_catalog_category_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [prod_catalog_category_type](/tables/prod_catalog_category_type.md) (`prod_catalog_category_type_id`)

# Referenced by

* [prod_catalog_category](/tables/prod_catalog_category.md) via `prod_catalog_category_type_id`
* [prod_catalog_category_type](/tables/prod_catalog_category_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."prod_catalog_category_type" LIMIT 10;
```
