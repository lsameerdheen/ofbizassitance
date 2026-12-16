---
type: PostgreSQL Table
title: public.product_store_keyword_ovrd
description: OFBiz product table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_keyword_ovrd
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_store_keyword_ovrd

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `keyword` | character varying(60) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `target` | character varying(255) | yes |  |  |  |
| `target_type_enum_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `target_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)

# Examples

```sql
SELECT * FROM "public"."product_store_keyword_ovrd" LIMIT 10;
```
