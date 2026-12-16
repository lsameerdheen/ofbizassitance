---
type: PostgreSQL Table
title: public.product_store_group
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_group
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_store_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_group_id` | character varying(20) | no |  | PK |  |
| `product_store_group_type_id` | character varying(20) | yes |  | FK |  |
| `primary_parent_group_id` | character varying(20) | yes |  | FK |  |
| `product_store_group_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `primary_parent_group_id` references [product_store_group](/tables/product_store_group.md) (`product_store_group_id`)
* `product_store_group_type_id` references [product_store_group_type](/tables/product_store_group_type.md) (`product_store_group_type_id`)

# Referenced by

* [product_price](/tables/product_price.md) via `product_store_group_id`
* [product_store](/tables/product_store.md) via `primary_store_group_id`
* [product_store_group](/tables/product_store_group.md) via `primary_parent_group_id`
* [product_store_group_member](/tables/product_store_group_member.md) via `product_store_group_id`
* [product_store_group_role](/tables/product_store_group_role.md) via `product_store_group_id`
* [product_store_group_rollup](/tables/product_store_group_rollup.md) via `product_store_group_id`
* [product_store_group_rollup](/tables/product_store_group_rollup.md) via `parent_group_id`
* [vendor_product](/tables/vendor_product.md) via `product_store_group_id`

# Examples

```sql
SELECT * FROM "public"."product_store_group" LIMIT 10;
```
