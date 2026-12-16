---
type: PostgreSQL Table
title: public.mrp_run_log
description: OFBiz other table with 21 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/mrp_run_log
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.mrp_run_log

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `mrp_run_log_id` | character varying(20) | no |  | PK |  |
| `mrp_id` | character varying(20) | yes |  |  |  |
| `job_id` | character varying(20) | yes |  |  |  |
| `mrp_name` | character varying(100) | yes |  |  |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `facility_group_id` | character varying(20) | yes |  |  |  |
| `default_years_offset` | numeric(20,0) | yes |  |  |  |
| `run_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `run_status_id` | character varying(20) | yes |  | FK |  |
| `outcome_message` | text | yes |  |  |  |
| `mrp_event_count` | numeric(20,0) | yes |  |  |  |
| `proposed_requirement_count` | numeric(20,0) | yes |  |  |  |
| `failure_reason` | character varying(100) | yes |  |  |  |
| `failure_message` | text | yes |  |  |  |
| `started_at` | timestamp with time zone | yes |  |  |  |
| `finished_at` | timestamp with time zone | yes |  |  |  |
| `duration_millis` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `run_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `run_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."mrp_run_log" LIMIT 10;
```
