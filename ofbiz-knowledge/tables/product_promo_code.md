---
type: PostgreSQL Table
title: public.product_promo_code
description: OFBiz product table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo_code
tags: [ofbiz, product, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: true
classified_by: rules
---

# public.product_promo_code

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_code_id` | character varying(20) | no |  | PK |  |
| `product_promo_id` | character varying(20) | yes |  | FK |  |
| `user_entered` | character(1) | yes |  |  |  |
| `require_email_or_party` | character(1) | yes |  |  |  |
| `use_limit_per_code` | numeric(20,0) | yes |  |  |  |
| `use_limit_per_customer` | numeric(20,0) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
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
* `product_promo_id` references [product_promo](/tables/product_promo.md) (`product_promo_id`)

# Referenced by

* [order_product_promo_code](/tables/order_product_promo_code.md) via `product_promo_code_id`
* [prod_promo_code_contact_mech](/tables/prod_promo_code_contact_mech.md) via `product_promo_code_id`
* [product_promo_code_email](/tables/product_promo_code_email.md) via `product_promo_code_id`
* [product_promo_code_party](/tables/product_promo_code_party.md) via `product_promo_code_id`
* [product_promo_use](/tables/product_promo_use.md) via `product_promo_code_id`
* [shopping_list](/tables/shopping_list.md) via `product_promo_code_id`

# Examples

```sql
SELECT * FROM "public"."product_promo_code" LIMIT 10;
```
