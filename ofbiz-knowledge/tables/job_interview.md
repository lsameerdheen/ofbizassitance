---
type: PostgreSQL Table
title: public.job_interview
description: OFBiz other table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/job_interview
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.job_interview

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `job_interview_id` | character varying(20) | no |  | PK |  |
| `job_interviewee_party_id` | character varying(20) | yes |  | FK |  |
| `job_requisition_id` | character varying(20) | yes |  | FK |  |
| `job_interviewer_party_id` | character varying(20) | yes |  | FK |  |
| `job_interview_type_id` | character varying(20) | yes |  | FK |  |
| `grade_secured_enum_id` | character varying(20) | yes |  | FK |  |
| `job_interview_result` | character varying(20) | yes |  |  |  |
| `job_interview_date` | date | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `grade_secured_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `job_interviewee_party_id` references [party](/tables/party.md) (`party_id`)
* `job_interview_type_id` references [job_interview_type](/tables/job_interview_type.md) (`job_interview_type_id`)
* `job_interviewer_party_id` references [party](/tables/party.md) (`party_id`)
* `job_requisition_id` references [job_requisition](/tables/job_requisition.md) (`job_requisition_id`)

# Examples

```sql
SELECT * FROM "public"."job_interview" LIMIT 10;
```
