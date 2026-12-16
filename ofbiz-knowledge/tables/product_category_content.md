---
type: PostgreSQL Table
title: public.product_category_content
description: OFBiz product table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_category_content
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_category_content

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_category_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(20) | no |  | PK |  |
| `prod_cat_content_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `purchase_from_date` | timestamp with time zone | yes |  |  |  |
| `purchase_thru_date` | timestamp with time zone | yes |  |  |  |
| `use_count_limit` | numeric(20,0) | yes |  |  |  |
| `use_days_limit` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `prod_cat_content_type_id` references [product_category_content_type](/tables/product_category_content_type.md) (`prod_cat_content_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_category_content" LIMIT 10;
```
