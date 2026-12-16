---
type: PostgreSQL Table
title: public.work_effort_trans_box
description: OFBiz workeffort table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_trans_box
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_trans_box

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `process_work_effort_id` | character varying(20) | no |  | PK |  |
| `to_activity_id` | character varying(60) | no |  | PK |  |
| `transition_id` | character varying(60) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `process_work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_trans_box" LIMIT 10;
```
