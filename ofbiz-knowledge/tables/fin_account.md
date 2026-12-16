---
type: PostgreSQL Table
title: public.fin_account
description: OFBiz accounting table with 21 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fin_account
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fin_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fin_account_id` | character varying(20) | no |  | PK |  |
| `fin_account_type_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  |  |  |
| `fin_account_name` | character varying(100) | yes |  |  |  |
| `fin_account_code` | character varying(255) | yes |  |  |  |
| `fin_account_pin` | character varying(255) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `organization_party_id` | character varying(20) | yes |  | FK |  |
| `owner_party_id` | character varying(20) | yes |  | FK |  |
| `post_to_gl_account_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `is_refundable` | character(1) | yes |  |  |  |
| `replenish_payment_id` | character varying(20) | yes |  | FK |  |
| `replenish_level` | numeric(18,2) | yes |  |  |  |
| `actual_balance` | numeric(18,2) | yes |  |  |  |
| `available_balance` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `post_to_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `owner_party_id` references [party](/tables/party.md) (`party_id`)
* `replenish_payment_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)
* `fin_account_type_id` references [fin_account_type](/tables/fin_account_type.md) (`fin_account_type_id`)

# Referenced by

* [fin_account_attribute](/tables/fin_account_attribute.md) via `fin_account_id`
* [fin_account_auth](/tables/fin_account_auth.md) via `fin_account_id`
* [fin_account_role](/tables/fin_account_role.md) via `fin_account_id`
* [fin_account_status](/tables/fin_account_status.md) via `fin_account_id`
* [fin_account_trans](/tables/fin_account_trans.md) via `fin_account_id`
* [order_payment_preference](/tables/order_payment_preference.md) via `fin_account_id`
* [payment_method](/tables/payment_method.md) via `fin_account_id`
* [return_header](/tables/return_header.md) via `fin_account_id`

# Examples

```sql
SELECT * FROM "public"."fin_account" LIMIT 10;
```
