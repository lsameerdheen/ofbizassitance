---
type: PostgreSQL Table
title: public.timesheet
description: OFBiz workeffort table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/timesheet
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.timesheet

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `timesheet_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `client_party_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `approved_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `approved_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `client_party_id` references [party](/tables/party.md) (`party_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [time_entry](/tables/time_entry.md) via `timesheet_id`
* [timesheet_role](/tables/timesheet_role.md) via `timesheet_id`

# Examples

```sql
SELECT * FROM "public"."timesheet" LIMIT 10;
```
