---
type: PostgreSQL Table
title: public.product_price
description: OFBiz product table with 25 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_price
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 87
---

# public.product_price

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `product_price_type_id` | character varying(20) | no |  | PK |  |
| `product_price_purpose_id` | character varying(20) | no |  | PK |  |
| `currency_uom_id` | character varying(20) | no |  | PK |  |
| `product_store_group_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `price` | numeric(18,3) | yes |  |  |  |
| `term_uom_id` | character varying(20) | yes |  | FK |  |
| `custom_price_calc_service` | character varying(20) | yes |  | FK |  |
| `price_without_tax` | numeric(18,3) | yes |  |  |  |
| `price_with_tax` | numeric(18,3) | yes |  |  |  |
| `tax_amount` | numeric(18,3) | yes |  |  |  |
| `tax_percentage` | numeric(18,6) | yes |  |  |  |
| `tax_auth_party_id` | character varying(20) | yes |  | FK |  |
| `tax_auth_geo_id` | character varying(20) | yes |  | FK |  |
| `tax_in_price` | character(1) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `tax_auth_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `tax_auth_party_id` references [party](/tables/party.md) (`party_id`)
* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `custom_price_calc_service` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `product_store_group_id` references [product_store_group](/tables/product_store_group.md) (`product_store_group_id`)
* `product_price_purpose_id` references [product_price_purpose](/tables/product_price_purpose.md) (`product_price_purpose_id`)
* `term_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `product_price_type_id` references [product_price_type](/tables/product_price_type.md) (`product_price_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_price" LIMIT 10;
```
