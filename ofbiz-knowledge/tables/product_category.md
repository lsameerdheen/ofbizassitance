---
type: PostgreSQL Table
title: public.product_category
description: OFBiz product table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_category
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 54
---

# public.product_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_category_id` | character varying(20) | no |  | PK |  |
| `product_category_type_id` | character varying(20) | yes |  | FK |  |
| `primary_parent_category_id` | character varying(20) | yes |  | FK |  |
| `category_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `long_description` | text | yes |  |  |  |
| `category_image_url` | character varying(2000) | yes |  |  |  |
| `link_one_image_url` | character varying(2000) | yes |  |  |  |
| `link_two_image_url` | character varying(2000) | yes |  |  |  |
| `detail_screen` | character varying(255) | yes |  |  |  |
| `show_in_select` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `primary_parent_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `product_category_type_id` references [product_category_type](/tables/product_category_type.md) (`product_category_type_id`)

# Referenced by

* [market_interest](/tables/market_interest.md) via `product_category_id`
* [party_need](/tables/party_need.md) via `product_category_id`
* [prod_catalog_category](/tables/prod_catalog_category.md) via `product_category_id`
* [product](/tables/product.md) via `primary_product_category_id`
* [product_category](/tables/product_category.md) via `primary_parent_category_id`
* [product_category_attribute](/tables/product_category_attribute.md) via `product_category_id`
* [product_category_content](/tables/product_category_content.md) via `product_category_id`
* [product_category_gl_account](/tables/product_category_gl_account.md) via `product_category_id`
* [product_category_link](/tables/product_category_link.md) via `product_category_id`
* [product_category_member](/tables/product_category_member.md) via `product_category_id`
* [product_category_role](/tables/product_category_role.md) via `product_category_id`
* [product_category_rollup](/tables/product_category_rollup.md) via `product_category_id`
* [product_category_rollup](/tables/product_category_rollup.md) via `parent_product_category_id`
* [product_feature_cat_grp_appl](/tables/product_feature_cat_grp_appl.md) via `product_category_id`
* [product_feature_category_appl](/tables/product_feature_category_appl.md) via `product_category_id`
* [product_promo_category](/tables/product_promo_category.md) via `product_category_id`
* [sales_forecast_detail](/tables/sales_forecast_detail.md) via `product_category_id`
* [subscription](/tables/subscription.md) via `product_category_id`
* [tax_authority_category](/tables/tax_authority_category.md) via `product_category_id`
* [tax_authority_rate_product](/tables/tax_authority_rate_product.md) via `product_category_id`

# Examples

```sql
SELECT * FROM "public"."product_category" LIMIT 10;
```
