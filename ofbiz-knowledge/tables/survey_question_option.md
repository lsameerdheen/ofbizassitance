---
type: PostgreSQL Table
title: public.survey_question_option
description: OFBiz content table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_question_option
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey_question_option

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_question_id` | character varying(20) | no |  | PK |  |
| `survey_option_seq_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `amount_base` | numeric(18,2) | yes |  |  |  |
| `amount_base_uom_id` | character varying(20) | yes |  |  |  |
| `weight_factor` | double precision | yes |  |  |  |
| `duration` | numeric(20,0) | yes |  |  |  |
| `duration_uom_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `survey_question_id` references [survey_question](/tables/survey_question.md) (`survey_question_id`)

# Referenced by

* [survey_question_appl](/tables/survey_question_appl.md) via `with_survey_question_id, with_survey_option_seq_id`
* [survey_response_answer](/tables/survey_response_answer.md) via `survey_question_id, survey_option_seq_id`

# Examples

```sql
SELECT * FROM "public"."survey_question_option" LIMIT 10;
```
