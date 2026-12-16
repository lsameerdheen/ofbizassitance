---
type: PostgreSQL Table
title: public.job_sandbox
description: OFBiz other table with 32 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/job_sandbox
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.job_sandbox

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `job_id` | character varying(20) | no |  | PK |  |
| `job_name` | character varying(100) | yes |  |  |  |
| `run_time` | timestamp with time zone | yes |  |  |  |
| `run_time_epoch` | numeric(20,0) | yes |  |  |  |
| `priority` | numeric(20,0) | yes |  |  |  |
| `pool_id` | character varying(100) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `parent_job_id` | character varying(20) | yes |  |  |  |
| `previous_job_id` | character varying(20) | yes |  |  |  |
| `service_name` | character varying(100) | yes |  |  |  |
| `loader_name` | character varying(100) | yes |  |  |  |
| `max_retry` | numeric(20,0) | yes |  |  |  |
| `current_retry_count` | numeric(20,0) | yes |  |  |  |
| `auth_user_login_id` | character varying(255) | yes |  | FK |  |
| `run_as_user` | character varying(255) | yes |  | FK |  |
| `runtime_data_id` | character varying(20) | yes |  | FK |  |
| `recurrence_info_id` | character varying(20) | yes |  | FK |  |
| `temp_expr_id` | character varying(20) | yes |  | FK |  |
| `current_recurrence_count` | numeric(20,0) | yes |  |  |  |
| `max_recurrence_count` | numeric(20,0) | yes |  |  |  |
| `run_by_instance_id` | character varying(20) | yes |  |  |  |
| `start_date_time` | timestamp with time zone | yes |  |  |  |
| `finish_date_time` | timestamp with time zone | yes |  |  |  |
| `cancel_date_time` | timestamp with time zone | yes |  |  |  |
| `job_result` | character varying(255) | yes |  |  |  |
| `recurrence_time_zone` | character varying(60) | yes |  |  |  |
| `lease_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `job_tracker_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `auth_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `recurrence_info_id` references [recurrence_info](/tables/recurrence_info.md) (`recurrence_info_id`)
* `runtime_data_id` references [runtime_data](/tables/runtime_data.md) (`runtime_data_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `temp_expr_id` references [temporal_expression](/tables/temporal_expression.md) (`temp_expr_id`)
* `job_tracker_id` references [job_tracker](/tables/job_tracker.md) (`job_tracker_id`)
* `run_as_user` references [user_login](/tables/user_login.md) (`user_login_id`)

# Referenced by

* [product_group_order](/tables/product_group_order.md) via `job_id`

# Examples

```sql
SELECT * FROM "public"."job_sandbox" LIMIT 10;
```
