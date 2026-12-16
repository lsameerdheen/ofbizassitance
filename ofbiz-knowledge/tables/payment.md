---
type: PostgreSQL Table
title: public.payment
description: OFBiz accounting table with 23 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_id` | character varying(20) | no |  | PK |  |
| `payment_type_id` | character varying(20) | yes |  | FK |  |
| `payment_method_type_id` | character varying(20) | yes |  | FK |  |
| `payment_method_id` | character varying(20) | yes |  | FK |  |
| `payment_gateway_response_id` | character varying(20) | yes |  | FK |  |
| `payment_preference_id` | character varying(20) | yes |  | FK |  |
| `party_id_from` | character varying(20) | yes |  | FK |  |
| `party_id_to` | character varying(20) | yes |  | FK |  |
| `role_type_id_to` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `effective_date` | timestamp with time zone | yes |  |  |  |
| `payment_ref_num` | character varying(60) | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `fin_account_trans_id` | character varying(20) | yes |  | FK |  |
| `override_gl_account_id` | character varying(20) | yes |  | FK |  |
| `actual_currency_amount` | numeric(18,2) | yes |  |  |  |
| `actual_currency_uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `actual_currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `fin_account_trans_id` references [fin_account_trans](/tables/fin_account_trans.md) (`fin_account_trans_id`)
* `party_id_from` references [party](/tables/party.md) (`party_id`)
* `payment_preference_id` references [order_payment_preference](/tables/order_payment_preference.md) (`order_payment_preference_id`)
* `override_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `payment_gateway_response_id` references [payment_gateway_response](/tables/payment_gateway_response.md) (`payment_gateway_response_id`)
* `payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)
* `payment_method_type_id` references [payment_method_type](/tables/payment_method_type.md) (`payment_method_type_id`)
* `payment_type_id` references [payment_type](/tables/payment_type.md) (`payment_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `party_id_to` references [party](/tables/party.md) (`party_id`)
* `role_type_id_to` references [role_type](/tables/role_type.md) (`role_type_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `payment_id`
* [deduction](/tables/deduction.md) via `payment_id`
* [fin_account_trans](/tables/fin_account_trans.md) via `payment_id`
* [payment_application](/tables/payment_application.md) via `payment_id`
* [payment_application](/tables/payment_application.md) via `to_payment_id`
* [payment_attribute](/tables/payment_attribute.md) via `payment_id`
* [payment_budget_allocation](/tables/payment_budget_allocation.md) via `payment_id`
* [payment_content](/tables/payment_content.md) via `payment_id`
* [payment_group_member](/tables/payment_group_member.md) via `payment_id`
* [perf_review](/tables/perf_review.md) via `payment_id`
* [return_item_response](/tables/return_item_response.md) via `payment_id`

# Examples

```sql
SELECT * FROM "public"."payment" LIMIT 10;
```
