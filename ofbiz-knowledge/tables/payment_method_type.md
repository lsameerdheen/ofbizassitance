---
type: PostgreSQL Table
title: public.payment_method_type
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_method_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_method_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_method_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `default_gl_account_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `default_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)

# Referenced by

* [order_payment_preference](/tables/order_payment_preference.md) via `payment_method_type_id`
* [payment](/tables/payment.md) via `payment_method_type_id`
* [payment_gateway_response](/tables/payment_gateway_response.md) via `payment_method_type_id`
* [payment_method](/tables/payment_method.md) via `payment_method_type_id`
* [payment_method_type_gl_account](/tables/payment_method_type_gl_account.md) via `payment_method_type_id`
* [product_payment_method_type](/tables/product_payment_method_type.md) via `payment_method_type_id`
* [product_store_payment_setting](/tables/product_store_payment_setting.md) via `payment_method_type_id`
* [product_store_vendor_payment](/tables/product_store_vendor_payment.md) via `payment_method_type_id`

# Examples

```sql
SELECT * FROM "public"."payment_method_type" LIMIT 10;
```
