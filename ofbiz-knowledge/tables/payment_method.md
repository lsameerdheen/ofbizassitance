---
type: PostgreSQL Table
title: public.payment_method
description: OFBiz accounting table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_method
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_method

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_method_id` | character varying(20) | no |  | PK |  |
| `payment_method_type_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `gl_account_id` | character varying(20) | yes |  | FK |  |
| `fin_account_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fin_account_id` references [fin_account](/tables/fin_account.md) (`fin_account_id`)
* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `payment_method_type_id` references [payment_method_type](/tables/payment_method_type.md) (`payment_method_type_id`)

# Referenced by

* [check_account](/tables/check_account.md) via `payment_method_id`
* [credit_card](/tables/credit_card.md) via `payment_method_id`
* [eft_account](/tables/eft_account.md) via `payment_method_id`
* [fin_account](/tables/fin_account.md) via `replenish_payment_id`
* [gift_card](/tables/gift_card.md) via `payment_method_id`
* [order_payment_preference](/tables/order_payment_preference.md) via `payment_method_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `refund_payment_method_id`
* [pay_pal_payment_method](/tables/pay_pal_payment_method.md) via `payment_method_id`
* [payment](/tables/payment.md) via `payment_method_id`
* [payment_gateway_response](/tables/payment_gateway_response.md) via `payment_method_id`
* [return_header](/tables/return_header.md) via `payment_method_id`
* [shopping_list](/tables/shopping_list.md) via `payment_method_id`

# Examples

```sql
SELECT * FROM "public"."payment_method" LIMIT 10;
```
