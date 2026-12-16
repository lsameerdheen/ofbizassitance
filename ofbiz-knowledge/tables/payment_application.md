---
type: PostgreSQL Table
title: public.payment_application
description: OFBiz accounting table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_application
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_application

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_application_id` | character varying(20) | no |  | PK |  |
| `payment_id` | character varying(20) | yes |  | FK |  |
| `invoice_id` | character varying(20) | yes |  | FK |  |
| `invoice_item_seq_id` | character varying(20) | yes |  |  |  |
| `billing_account_id` | character varying(20) | yes |  | FK |  |
| `override_gl_account_id` | character varying(20) | yes |  | FK |  |
| `to_payment_id` | character varying(20) | yes |  | FK |  |
| `tax_auth_geo_id` | character varying(20) | yes |  | FK |  |
| `amount_applied` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `billing_account_id` references [billing_account](/tables/billing_account.md) (`billing_account_id`)
* `tax_auth_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `invoice_id` references [invoice](/tables/invoice.md) (`invoice_id`)
* `override_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `payment_id` references [payment](/tables/payment.md) (`payment_id`)
* `to_payment_id` references [payment](/tables/payment.md) (`payment_id`)

# Examples

```sql
SELECT * FROM "public"."payment_application" LIMIT 10;
```
