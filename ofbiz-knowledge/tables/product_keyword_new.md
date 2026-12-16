---
type: PostgreSQL Table
title: public.product_keyword_new
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_keyword_new
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 981
---

# public.product_keyword_new

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `keyword` | character varying(60) | no |  | PK |  |
| `keyword_type_id` | character varying(20) | no |  | PK |  |
| `relevancy_weight` | numeric(20,0) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id` references [product](/tables/product.md) (`product_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `keyword_type_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Examples

```sql
SELECT * FROM "public"."product_keyword_new" LIMIT 10;
```
