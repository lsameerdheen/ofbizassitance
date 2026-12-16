---
type: PostgreSQL Table
title: public.invoice
description: OFBiz accounting table with 20 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.invoice

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_id` | character varying(20) | no |  | PK |  |
| `invoice_type_id` | character varying(20) | yes |  | FK |  |
| `party_id_from` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `billing_account_id` | character varying(20) | yes |  | FK |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `invoice_date` | timestamp with time zone | yes |  |  |  |
| `due_date` | timestamp with time zone | yes |  |  |  |
| `paid_date` | timestamp with time zone | yes |  |  |  |
| `invoice_message` | character varying(255) | yes |  |  |  |
| `reference_number` | character varying(60) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `recurrence_info_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `billing_account_id` references [billing_account](/tables/billing_account.md) (`billing_account_id`)
* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `invoice_type_id` references [invoice_type](/tables/invoice_type.md) (`invoice_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `party_id_from` references [party](/tables/party.md) (`party_id`)
* `recurrence_info_id` references [recurrence_info](/tables/recurrence_info.md) (`recurrence_info_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `invoice_id`
* [invoice_attribute](/tables/invoice_attribute.md) via `invoice_id`
* [invoice_contact_mech](/tables/invoice_contact_mech.md) via `invoice_id`
* [invoice_content](/tables/invoice_content.md) via `invoice_id`
* [invoice_item](/tables/invoice_item.md) via `invoice_id`
* [invoice_note](/tables/invoice_note.md) via `invoice_id`
* [invoice_role](/tables/invoice_role.md) via `invoice_id`
* [invoice_status](/tables/invoice_status.md) via `invoice_id`
* [invoice_term](/tables/invoice_term.md) via `invoice_id`
* [payment_application](/tables/payment_application.md) via `invoice_id`

# Examples

```sql
SELECT * FROM "public"."invoice" LIMIT 10;
```
