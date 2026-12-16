---
type: PostgreSQL Table
title: public.work_effort_party_assignment
description: OFBiz workeffort table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_party_assignment
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_party_assignment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `assigned_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `status_date_time` | timestamp with time zone | yes |  |  |  |
| `expectation_enum_id` | character varying(20) | yes |  | FK |  |
| `delegate_reason_enum_id` | character varying(20) | yes |  | FK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `must_rsvp` | character(1) | yes |  |  |  |
| `availability_status_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `assigned_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `availability_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `delegate_reason_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `expectation_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Referenced by

* [application_sandbox](/tables/application_sandbox.md) via `work_effort_id, party_id, role_type_id, from_date`

# Examples

```sql
SELECT * FROM "public"."work_effort_party_assignment" LIMIT 10;
```
