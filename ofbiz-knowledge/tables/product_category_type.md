---
type: PostgreSQL Table
title: public.product_category_type
description: OFBiz product table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_category_type
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_category_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_category_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [product_category_type](/tables/product_category_type.md) (`product_category_type_id`)

# Referenced by

* [product_category](/tables/product_category.md) via `product_category_type_id`
* [product_category_type](/tables/product_category_type.md) via `parent_type_id`
* [product_category_type_attr](/tables/product_category_type_attr.md) via `product_category_type_id`

# Examples

```sql
SELECT * FROM "public"."product_category_type" LIMIT 10;
```
