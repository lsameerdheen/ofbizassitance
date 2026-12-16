---
type: PostgreSQL Table
title: public.product_maint_type
description: OFBiz product table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_maint_type
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_maint_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_maint_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [product_maint_type](/tables/product_maint_type.md) (`product_maint_type_id`)

# Referenced by

* [fixed_asset_maint](/tables/fixed_asset_maint.md) via `product_maint_type_id`
* [product_maint](/tables/product_maint.md) via `product_maint_type_id`
* [product_maint_type](/tables/product_maint_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."product_maint_type" LIMIT 10;
```
