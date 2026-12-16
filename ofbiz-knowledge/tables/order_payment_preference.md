---
type: PostgreSQL Table
title: public.order_payment_preference
description: OFBiz order table with 28 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_payment_preference
tags: [ofbiz, order, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: true
classified_by: rules
---

# public.order_payment_preference

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_payment_preference_id` | character varying(20) | no |  | PK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  |  |  |
| `ship_group_seq_id` | character varying(20) | yes |  |  |  |
| `product_price_purpose_id` | character varying(20) | yes |  | FK |  |
| `payment_method_type_id` | character varying(20) | yes |  | FK |  |
| `payment_method_id` | character varying(20) | yes |  | FK |  |
| `fin_account_id` | character varying(20) | yes |  | FK |  |
| `security_code` | character varying(255) | yes |  |  |  |
| `track2` | character varying(255) | yes |  |  |  |
| `present_flag` | character(1) | yes |  |  |  |
| `swiped_flag` | character(1) | yes |  |  |  |
| `overflow_flag` | character(1) | yes |  |  |  |
| `max_amount` | numeric(18,2) | yes |  |  |  |
| `process_attempt` | numeric(20,0) | yes |  |  |  |
| `billing_postal_code` | character varying(60) | yes |  |  |  |
| `manual_auth_code` | character varying(60) | yes |  |  |  |
| `manual_ref_num` | character varying(60) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `needs_nsf_retry` | character(1) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fin_account_id` references [fin_account](/tables/fin_account.md) (`fin_account_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)
* `payment_method_type_id` references [payment_method_type](/tables/payment_method_type.md) (`payment_method_type_id`)
* `product_price_purpose_id` references [product_price_purpose](/tables/product_price_purpose.md) (`product_price_purpose_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)

# Referenced by

* [payment](/tables/payment.md) via `payment_preference_id`
* [payment_gateway_response](/tables/payment_gateway_response.md) via `order_payment_preference_id`
* [return_item_response](/tables/return_item_response.md) via `order_payment_preference_id`

# Examples

```sql
SELECT * FROM "public"."order_payment_preference" LIMIT 10;
```
