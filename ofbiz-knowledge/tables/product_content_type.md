---
type: PostgreSQL Table
title: public.product_content_type
description: OFBiz product table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_content_type
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 61
---

# public.product_content_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_content_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [product_content_type](/tables/product_content_type.md) (`product_content_type_id`)

# Referenced by

* [product_content](/tables/product_content.md) via `product_content_type_id`
* [product_content_type](/tables/product_content_type.md) via `parent_type_id`
* [product_promo_content](/tables/product_promo_content.md) via `product_promo_content_type_id`

# Examples

```sql
SELECT * FROM "public"."product_content_type" LIMIT 10;
```
