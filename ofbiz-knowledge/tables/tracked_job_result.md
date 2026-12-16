---
type: PostgreSQL Table
title: public.tracked_job_result
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tracked_job_result
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.tracked_job_result

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `job_tracker_id` | character varying(255) | no |  | PK |  |
| `job_tracker_result_seq_id` | character varying(20) | no |  | PK |  |
| `result_message` | character varying(255) | yes |  |  |  |
| `result_code` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `job_tracker_id` references [job_tracker](/tables/job_tracker.md) (`job_tracker_id`)

# Examples

```sql
SELECT * FROM "public"."tracked_job_result" LIMIT 10;
```
