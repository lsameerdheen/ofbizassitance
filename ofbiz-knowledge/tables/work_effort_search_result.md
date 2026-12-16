---
type: PostgreSQL Table
title: public.work_effort_search_result
description: OFBiz workeffort table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_search_result
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_search_result

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_search_result_id` | character varying(20) | no |  | PK |  |
| `visit_id` | character varying(20) | yes |  |  |  |
| `order_by_name` | character varying(255) | yes |  |  |  |
| `is_ascending` | character(1) | yes |  |  |  |
| `num_results` | numeric(20,0) | yes |  |  |  |
| `seconds_total` | double precision | yes |  |  |  |
| `search_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [work_effort_search_constraint](/tables/work_effort_search_constraint.md) via `work_effort_search_result_id`

# Examples

```sql
SELECT * FROM "public"."work_effort_search_result" LIMIT 10;
```
