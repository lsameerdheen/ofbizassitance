---
type: PostgreSQL Table
title: public.fin_account_auth
description: OFBiz accounting table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fin_account_auth
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fin_account_auth

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fin_account_auth_id` | character varying(20) | no |  | PK |  |
| `fin_account_id` | character varying(20) | yes |  | FK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  |  |  |
| `authorization_date` | timestamp with time zone | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fin_account_id` references [fin_account](/tables/fin_account.md) (`fin_account_id`)

# Examples

```sql
SELECT * FROM "public"."fin_account_auth" LIMIT 10;
```
