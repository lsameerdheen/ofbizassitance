---
type: PostgreSQL Table
title: public.job_requisition
description: OFBiz other table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/job_requisition
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.job_requisition

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `job_requisition_id` | character varying(20) | no |  | PK |  |
| `duration_months` | numeric(20,0) | yes |  |  |  |
| `age` | numeric(20,0) | yes |  |  |  |
| `gender` | character(1) | yes |  |  |  |
| `experience_months` | numeric(20,0) | yes |  |  |  |
| `experience_years` | numeric(20,0) | yes |  |  |  |
| `qualification` | character varying(60) | yes |  |  |  |
| `job_location` | character varying(20) | yes |  |  |  |
| `skill_type_id` | character varying(20) | yes |  | FK |  |
| `no_of_resources` | numeric(20,0) | yes |  |  |  |
| `job_posting_type_enum_id` | character varying(20) | yes |  | FK |  |
| `job_requisition_date` | date | yes |  |  |  |
| `exam_type_enum_id` | character varying(20) | yes |  | FK |  |
| `required_on_date` | date | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `exam_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `job_posting_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `skill_type_id` references [skill_type](/tables/skill_type.md) (`skill_type_id`)

# Referenced by

* [employment_app](/tables/employment_app.md) via `job_requisition_id`
* [job_interview](/tables/job_interview.md) via `job_requisition_id`

# Examples

```sql
SELECT * FROM "public"."job_requisition" LIMIT 10;
```
