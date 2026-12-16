---
type: PostgreSQL Table
title: public.return_item_response
description: OFBiz order table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/return_item_response
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.return_item_response

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `return_item_response_id` | character varying(20) | no |  | PK |  |
| `order_payment_preference_id` | character varying(20) | yes |  | FK |  |
| `replacement_order_id` | character varying(20) | yes |  | FK |  |
| `payment_id` | character varying(20) | yes |  | FK |  |
| `billing_account_id` | character varying(20) | yes |  | FK |  |
| `fin_account_trans_id` | character varying(20) | yes |  | FK |  |
| `response_amount` | numeric(18,2) | yes |  |  |  |
| `response_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `billing_account_id` references [billing_account](/tables/billing_account.md) (`billing_account_id`)
* `fin_account_trans_id` references [fin_account_trans](/tables/fin_account_trans.md) (`fin_account_trans_id`)
* `order_payment_preference_id` references [order_payment_preference](/tables/order_payment_preference.md) (`order_payment_preference_id`)
* `payment_id` references [payment](/tables/payment.md) (`payment_id`)
* `replacement_order_id` references [order_header](/tables/order_header.md) (`order_id`)

# Referenced by

* [return_item](/tables/return_item.md) via `return_item_response_id`

# Examples

```sql
SELECT * FROM "public"."return_item_response" LIMIT 10;
```
