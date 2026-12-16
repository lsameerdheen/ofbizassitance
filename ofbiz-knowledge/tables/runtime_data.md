---
type: PostgreSQL Table
title: public.runtime_data
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/runtime_data
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.runtime_data

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `runtime_data_id` | character varying(20) | no |  | PK |  |
| `runtime_info` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [application_sandbox](/tables/application_sandbox.md) via `runtime_data_id`
* [job_sandbox](/tables/job_sandbox.md) via `runtime_data_id`
* [work_effort](/tables/work_effort.md) via `runtime_data_id`

# Examples

```sql
SELECT * FROM "public"."runtime_data" LIMIT 10;
```
