---
type: PostgreSQL Table
title: public.fin_account_status
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fin_account_status
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fin_account_status

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fin_account_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | no |  | PK |  |
| `status_date` | timestamp with time zone | no |  | PK |  |
| `status_end_date` | timestamp with time zone | yes |  |  |  |
| `change_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fin_account_id` references [fin_account](/tables/fin_account.md) (`fin_account_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `change_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."fin_account_status" LIMIT 10;
```
