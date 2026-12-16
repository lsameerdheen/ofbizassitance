---
type: PostgreSQL Table
title: public.billing_account
description: OFBiz accounting table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/billing_account
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.billing_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `billing_account_id` | character varying(20) | no |  | PK |  |
| `account_limit` | numeric(18,2) | yes |  |  |  |
| `account_currency_uom_id` | character varying(20) | yes |  | FK |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `external_account_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `account_currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)

# Referenced by

* [billing_account_role](/tables/billing_account_role.md) via `billing_account_id`
* [billing_account_term](/tables/billing_account_term.md) via `billing_account_id`
* [invoice](/tables/invoice.md) via `billing_account_id`
* [order_header](/tables/order_header.md) via `billing_account_id`
* [payment_application](/tables/payment_application.md) via `billing_account_id`
* [return_header](/tables/return_header.md) via `billing_account_id`
* [return_item_response](/tables/return_item_response.md) via `billing_account_id`

# Examples

```sql
SELECT * FROM "public"."billing_account" LIMIT 10;
```
