---
type: PostgreSQL Table
title: public.prod_catalog
description: OFBiz product table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/prod_catalog
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.prod_catalog

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `prod_catalog_id` | character varying(20) | no |  | PK |  |
| `catalog_name` | character varying(100) | yes |  |  |  |
| `use_quick_add` | character(1) | yes |  |  |  |
| `style_sheet` | character varying(2000) | yes |  |  |  |
| `header_logo` | character varying(2000) | yes |  |  |  |
| `content_path_prefix` | character varying(255) | yes |  |  |  |
| `template_path_prefix` | character varying(255) | yes |  |  |  |
| `view_allow_perm_reqd` | character(1) | yes |  |  |  |
| `purchase_allow_perm_reqd` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [cart_abandoned_line](/tables/cart_abandoned_line.md) via `prod_catalog_id`
* [prod_catalog_category](/tables/prod_catalog_category.md) via `prod_catalog_id`
* [prod_catalog_inv_facility](/tables/prod_catalog_inv_facility.md) via `prod_catalog_id`
* [prod_catalog_role](/tables/prod_catalog_role.md) via `prod_catalog_id`
* [product_store_catalog](/tables/product_store_catalog.md) via `prod_catalog_id`

# Examples

```sql
SELECT * FROM "public"."prod_catalog" LIMIT 10;
```
