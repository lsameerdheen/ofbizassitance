---
type: PostgreSQL Table
title: public.gl_reconciliation
description: OFBiz accounting table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_reconciliation
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_reconciliation

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_reconciliation_id` | character varying(20) | no |  | PK |  |
| `gl_reconciliation_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `gl_account_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `organization_party_id` | character varying(20) | yes |  | FK |  |
| `reconciled_balance` | numeric(18,2) | yes |  |  |  |
| `opening_balance` | numeric(18,2) | yes |  |  |  |
| `reconciled_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [fin_account_trans](/tables/fin_account_trans.md) via `gl_reconciliation_id`
* [gl_reconciliation_entry](/tables/gl_reconciliation_entry.md) via `gl_reconciliation_id`

# Examples

```sql
SELECT * FROM "public"."gl_reconciliation" LIMIT 10;
```
