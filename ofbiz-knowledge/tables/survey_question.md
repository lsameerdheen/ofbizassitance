---
type: PostgreSQL Table
title: public.survey_question
description: OFBiz content table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_question
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
row_estimate: 133
---

# public.survey_question

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_question_id` | character varying(20) | no |  | PK |  |
| `survey_question_category_id` | character varying(20) | yes |  | FK |  |
| `survey_question_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `question` | text | yes |  |  |  |
| `hint` | text | yes |  |  |  |
| `enum_type_id` | character varying(20) | yes |  |  |  |
| `geo_id` | character varying(20) | yes |  | FK |  |
| `format_string` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `survey_question_category_id` references [survey_question_category](/tables/survey_question_category.md) (`survey_question_category_id`)
* `survey_question_type_id` references [survey_question_type](/tables/survey_question_type.md) (`survey_question_type_id`)

# Referenced by

* [survey_question_appl](/tables/survey_question_appl.md) via `survey_question_id`
* [survey_question_option](/tables/survey_question_option.md) via `survey_question_id`
* [survey_response_answer](/tables/survey_response_answer.md) via `survey_question_id`

# Examples

```sql
SELECT * FROM "public"."survey_question" LIMIT 10;
```
