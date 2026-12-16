---
type: PostgreSQL Table
title: public.survey_question_appl
description: OFBiz content table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_question_appl
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
row_estimate: 133
---

# public.survey_question_appl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_id` | character varying(20) | no |  | PK |  |
| `survey_question_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `survey_page_seq_id` | character varying(20) | yes |  |  |  |
| `survey_multi_resp_id` | character varying(20) | yes |  |  |  |
| `survey_multi_resp_col_id` | character varying(20) | yes |  |  |  |
| `required_field` | character(1) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `external_field_ref` | character varying(255) | yes |  |  |  |
| `with_survey_question_id` | character varying(20) | yes |  | FK |  |
| `with_survey_option_seq_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `survey_id` references [survey](/tables/survey.md) (`survey_id`)
* `survey_question_id` references [survey_question](/tables/survey_question.md) (`survey_question_id`)
* `with_survey_question_id, with_survey_option_seq_id` references [survey_question_option](/tables/survey_question_option.md) (`survey_question_id, survey_option_seq_id`)

# Examples

```sql
SELECT * FROM "public"."survey_question_appl" LIMIT 10;
```
