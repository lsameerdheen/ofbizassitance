---
type: PostgreSQL Table
title: public.work_effort_good_standard_type
description: OFBiz workeffort table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_good_standard_type
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_good_standard_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_good_std_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [work_effort_good_standard_type](/tables/work_effort_good_standard_type.md) (`work_effort_good_std_type_id`)

# Referenced by

* [work_effort_good_standard](/tables/work_effort_good_standard.md) via `work_effort_good_std_type_id`
* [work_effort_good_standard_type](/tables/work_effort_good_standard_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."work_effort_good_standard_type" LIMIT 10;
```
