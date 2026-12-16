---
type: PostgreSQL Table
title: public.work_effort_assoc
description: OFBiz workeffort table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_assoc
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id_from` | character varying(20) | no |  | PK |  |
| `work_effort_id_to` | character varying(20) | no |  | PK |  |
| `work_effort_assoc_type_id` | character varying(20) | no |  | PK |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `work_effort_id_from` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `work_effort_id_to` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `work_effort_assoc_type_id` references [work_effort_assoc_type](/tables/work_effort_assoc_type.md) (`work_effort_assoc_type_id`)

# Referenced by

* [work_effort_assoc_attribute](/tables/work_effort_assoc_attribute.md) via `work_effort_id_from, work_effort_id_to, work_effort_assoc_type_id, from_date`

# Examples

```sql
SELECT * FROM "public"."work_effort_assoc" LIMIT 10;
```
