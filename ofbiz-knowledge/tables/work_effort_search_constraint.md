---
type: PostgreSQL Table
title: public.work_effort_search_constraint
description: OFBiz workeffort table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_search_constraint
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_search_constraint

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_search_result_id` | character varying(20) | no |  | PK |  |
| `constraint_seq_id` | character varying(20) | no |  | PK |  |
| `constraint_name` | character varying(255) | yes |  |  |  |
| `info_string` | character varying(255) | yes |  |  |  |
| `include_sub_work_efforts` | character(1) | yes |  |  |  |
| `is_and` | character(1) | yes |  |  |  |
| `any_prefix` | character(1) | yes |  |  |  |
| `any_suffix` | character(1) | yes |  |  |  |
| `remove_stems` | character(1) | yes |  |  |  |
| `low_value` | character varying(60) | yes |  |  |  |
| `high_value` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `work_effort_search_result_id` references [work_effort_search_result](/tables/work_effort_search_result.md) (`work_effort_search_result_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_search_constraint" LIMIT 10;
```
