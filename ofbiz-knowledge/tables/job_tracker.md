---
type: PostgreSQL Table
title: public.job_tracker
description: OFBiz other table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/job_tracker
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.job_tracker

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `job_tracker_id` | character varying(255) | no |  | PK |  |
| `service_name` | character varying(255) | yes |  |  |  |
| `runtime_data_id` | character varying(20) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `jobs_total_qty` | numeric(20,0) | yes |  |  |  |
| `persist_result` | character(1) | yes |  |  |  |
| `run_as_user` | character varying(255) | yes |  |  |  |
| `start_date` | timestamp with time zone | yes |  |  |  |
| `completion_date` | timestamp with time zone | yes |  |  |  |
| `cancel_date` | timestamp with time zone | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [job_sandbox](/tables/job_sandbox.md) via `job_tracker_id`
* [tracked_job_result](/tables/tracked_job_result.md) via `job_tracker_id`

# Examples

```sql
SELECT * FROM "public"."job_tracker" LIMIT 10;
```
