---
type: PostgreSQL Table
title: public.product_promo
description: OFBiz product table with 19 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_promo

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_id` | character varying(20) | no |  | PK |  |
| `promo_name` | character varying(100) | yes |  |  |  |
| `promo_text` | character varying(255) | yes |  |  |  |
| `user_entered` | character(1) | yes |  |  |  |
| `show_to_customer` | character(1) | yes |  |  |  |
| `require_code` | character(1) | yes |  |  |  |
| `use_limit_per_order` | numeric(20,0) | yes |  |  |  |
| `use_limit_per_customer` | numeric(20,0) | yes |  |  |  |
| `use_limit_per_promotion` | numeric(20,0) | yes |  |  |  |
| `billback_factor` | numeric(18,6) | yes |  |  |  |
| `override_org_party_id` | character varying(20) | yes |  | FK |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `override_org_party_id` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [agreement_promo_appl](/tables/agreement_promo_appl.md) via `product_promo_id`
* [marketing_campaign_promo](/tables/marketing_campaign_promo.md) via `product_promo_id`
* [order_adjustment](/tables/order_adjustment.md) via `product_promo_id`
* [product_promo_action](/tables/product_promo_action.md) via `product_promo_id`
* [product_promo_category](/tables/product_promo_category.md) via `product_promo_id`
* [product_promo_code](/tables/product_promo_code.md) via `product_promo_id`
* [product_promo_cond](/tables/product_promo_cond.md) via `product_promo_id`
* [product_promo_content](/tables/product_promo_content.md) via `product_promo_id`
* [product_promo_product](/tables/product_promo_product.md) via `product_promo_id`
* [product_promo_rule](/tables/product_promo_rule.md) via `product_promo_id`
* [product_promo_use](/tables/product_promo_use.md) via `product_promo_id`
* [product_store_promo_appl](/tables/product_store_promo_appl.md) via `product_promo_id`
* [quote_adjustment](/tables/quote_adjustment.md) via `product_promo_id`
* [return_adjustment](/tables/return_adjustment.md) via `product_promo_id`

# Examples

```sql
SELECT * FROM "public"."product_promo" LIMIT 10;
```
