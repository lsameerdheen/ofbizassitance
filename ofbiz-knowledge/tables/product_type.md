---
type: PostgreSQL Table
title: public.product_type
description: OFBiz product table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_type
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `is_physical` | character(1) | yes |  |  |  |
| `is_digital` | character(1) | yes |  |  |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [product_type](/tables/product_type.md) (`product_type_id`)

# Referenced by

* [product](/tables/product.md) via `product_type_id`
* [product_type](/tables/product_type.md) via `parent_type_id`
* [product_type_attr](/tables/product_type_attr.md) via `product_type_id`

# Examples

```sql
SELECT * FROM "public"."product_type" LIMIT 10;
```
