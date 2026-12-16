---
type: PostgreSQL Table
title: public.empl_leave_reason_type
description: OFBiz humanres table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/empl_leave_reason_type
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.empl_leave_reason_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `empl_leave_reason_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [empl_leave_reason_type](/tables/empl_leave_reason_type.md) (`empl_leave_reason_type_id`)

# Referenced by

* [empl_leave](/tables/empl_leave.md) via `empl_leave_reason_type_id`
* [empl_leave_reason_type](/tables/empl_leave_reason_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."empl_leave_reason_type" LIMIT 10;
```
