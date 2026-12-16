---
type: PostgreSQL Table
title: public.quote_adjustment
description: OFBiz order table with 31 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote_adjustment
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote_adjustment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `quote_adjustment_id` | character varying(20) | no |  | PK |  |
| `quote_adjustment_type_id` | character varying(20) | yes |  | FK |  |
| `quote_id` | character varying(20) | yes |  | FK |  |
| `quote_item_seq_id` | character varying(20) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `product_promo_id` | character varying(20) | yes |  | FK |  |
| `product_promo_rule_id` | character varying(20) | yes |  |  |  |
| `product_promo_action_seq_id` | character varying(20) | yes |  |  |  |
| `product_feature_id` | character varying(20) | yes |  |  |  |
| `corresponding_product_id` | character varying(20) | yes |  |  |  |
| `source_reference_id` | character varying(60) | yes |  |  |  |
| `source_percentage` | numeric(18,6) | yes |  |  |  |
| `customer_reference_id` | character varying(60) | yes |  |  |  |
| `primary_geo_id` | character varying(20) | yes |  | FK |  |
| `secondary_geo_id` | character varying(20) | yes |  | FK |  |
| `exempt_amount` | numeric(18,2) | yes |  |  |  |
| `tax_auth_geo_id` | character varying(20) | yes |  | FK |  |
| `tax_auth_party_id` | character varying(20) | yes |  | FK |  |
| `override_gl_account_id` | character varying(20) | yes |  | FK |  |
| `include_in_tax` | character(1) | yes |  |  |  |
| `include_in_shipping` | character(1) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `override_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `quote_id` references [quote](/tables/quote.md) (`quote_id`)
* `primary_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `product_promo_id` references [product_promo](/tables/product_promo.md) (`product_promo_id`)
* `secondary_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `tax_auth_geo_id, tax_auth_party_id` references [tax_authority](/tables/tax_authority.md) (`tax_auth_geo_id, tax_auth_party_id`)
* `quote_adjustment_type_id` references [order_adjustment_type](/tables/order_adjustment_type.md) (`order_adjustment_type_id`)
* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."quote_adjustment" LIMIT 10;
```
