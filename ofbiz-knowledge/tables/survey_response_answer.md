---
type: PostgreSQL Table
title: public.survey_response_answer
description: OFBiz content table with 22 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_response_answer
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey_response_answer

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_response_id` | character varying(20) | no |  | PK |  |
| `survey_question_id` | character varying(20) | no |  | PK |  |
| `survey_multi_resp_col_id` | character varying(20) | no |  | PK |  |
| `survey_multi_resp_id` | character varying(20) | yes |  |  |  |
| `boolean_response` | character(1) | yes |  |  |  |
| `currency_response` | numeric(18,2) | yes |  |  |  |
| `float_response` | double precision | yes |  |  |  |
| `numeric_response` | numeric(20,0) | yes |  |  |  |
| `text_response` | text | yes |  |  |  |
| `survey_option_seq_id` | character varying(20) | yes |  | FK |  |
| `content_id` | character varying(20) | yes |  | FK |  |
| `answered_date` | timestamp with time zone | yes |  |  |  |
| `amount_base` | numeric(18,2) | yes |  |  |  |
| `amount_base_uom_id` | character varying(20) | yes |  |  |  |
| `weight_factor` | double precision | yes |  |  |  |
| `duration` | numeric(20,0) | yes |  |  |  |
| `duration_uom_id` | character varying(20) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `survey_question_id, survey_option_seq_id` references [survey_question_option](/tables/survey_question_option.md) (`survey_question_id, survey_option_seq_id`)
* `survey_question_id` references [survey_question](/tables/survey_question.md) (`survey_question_id`)
* `survey_response_id` references [survey_response](/tables/survey_response.md) (`survey_response_id`)

# Examples

```sql
SELECT * FROM "public"."survey_response_answer" LIMIT 10;
```
