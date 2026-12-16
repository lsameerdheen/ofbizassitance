---
type: PostgreSQL Table
title: public.product_promo_content
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo_content
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_promo_content

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(20) | no |  | PK |  |
| `product_promo_content_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `product_promo_id` references [product_promo](/tables/product_promo.md) (`product_promo_id`)
* `product_promo_content_type_id` references [product_content_type](/tables/product_content_type.md) (`product_content_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_promo_content" LIMIT 10;
```
