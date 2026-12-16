---
type: PostgreSQL Table
title: public.gl_account_history
description: OFBiz accounting table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account_history
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
row_estimate: 65
---

# public.gl_account_history

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `custom_time_period_id` | character varying(20) | no |  | PK |  |
| `opening_balance` | numeric(18,2) | yes |  |  |  |
| `posted_debits` | numeric(18,2) | yes |  |  |  |
| `posted_credits` | numeric(18,2) | yes |  |  |  |
| `ending_balance` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `custom_time_period_id` references [custom_time_period](/tables/custom_time_period.md) (`custom_time_period_id`)
* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."gl_account_history" LIMIT 10;
```
