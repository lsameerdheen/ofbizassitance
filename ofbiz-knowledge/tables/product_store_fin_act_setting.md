---
type: PostgreSQL Table
title: public.product_store_fin_act_setting
description: OFBiz product table with 19 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_fin_act_setting
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_store_fin_act_setting

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `fin_account_type_id` | character varying(20) | no |  | PK |  |
| `require_pin_code` | character(1) | yes |  |  |  |
| `validate_g_c_fin_acct` | character(1) | yes |  |  |  |
| `account_code_length` | numeric(20,0) | yes |  |  |  |
| `pin_code_length` | numeric(20,0) | yes |  |  |  |
| `account_valid_days` | numeric(20,0) | yes |  |  |  |
| `auth_valid_days` | numeric(20,0) | yes |  |  |  |
| `purchase_survey_id` | character varying(20) | yes |  | FK |  |
| `purch_survey_send_to` | character varying(20) | yes |  |  |  |
| `purch_survey_copy_me` | character varying(20) | yes |  |  |  |
| `allow_auth_to_negative` | character(1) | yes |  |  |  |
| `min_balance` | numeric(18,2) | yes |  |  |  |
| `replenish_threshold` | numeric(18,2) | yes |  |  |  |
| `replenish_method_enum_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `replenish_method_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `fin_account_type_id` references [fin_account_type](/tables/fin_account_type.md) (`fin_account_type_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `purchase_survey_id` references [survey](/tables/survey.md) (`survey_id`)

# Examples

```sql
SELECT * FROM "public"."product_store_fin_act_setting" LIMIT 10;
```
