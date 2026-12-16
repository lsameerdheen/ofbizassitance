---
type: PostgreSQL Table
title: public.payment_gateway_response
description: OFBiz accounting table with 26 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_gateway_response
tags: [ofbiz, accounting, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: true
classified_by: rules
---

# public.payment_gateway_response

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_gateway_response_id` | character varying(20) | no |  | PK |  |
| `payment_service_type_enum_id` | character varying(20) | yes |  | FK |  |
| `order_payment_preference_id` | character varying(20) | yes |  | FK |  |
| `payment_method_type_id` | character varying(20) | yes |  | FK |  |
| `payment_method_id` | character varying(20) | yes |  | FK |  |
| `trans_code_enum_id` | character varying(20) | yes |  | FK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `reference_num` | character varying(60) | yes |  |  |  |
| `alt_reference` | character varying(60) | yes |  |  |  |
| `sub_reference` | character varying(60) | yes |  |  |  |
| `gateway_code` | character varying(60) | yes |  |  |  |
| `gateway_flag` | character varying(60) | yes |  |  |  |
| `gateway_avs_result` | character varying(60) | yes |  |  |  |
| `gateway_cv_result` | character varying(60) | yes |  |  |  |
| `gateway_score_result` | character varying(60) | yes |  |  |  |
| `gateway_message` | character varying(255) | yes |  |  |  |
| `transaction_date` | timestamp with time zone | yes |  |  |  |
| `result_declined` | character(1) | yes |  |  |  |
| `result_nsf` | character(1) | yes |  |  |  |
| `result_bad_expire` | character(1) | yes |  |  |  |
| `result_bad_card_number` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `order_payment_preference_id` references [order_payment_preference](/tables/order_payment_preference.md) (`order_payment_preference_id`)
* `payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)
* `payment_method_type_id` references [payment_method_type](/tables/payment_method_type.md) (`payment_method_type_id`)
* `payment_service_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `trans_code_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Referenced by

* [payment](/tables/payment.md) via `payment_gateway_response_id`
* [payment_gateway_resp_msg](/tables/payment_gateway_resp_msg.md) via `payment_gateway_response_id`

# Examples

```sql
SELECT * FROM "public"."payment_gateway_response" LIMIT 10;
```
