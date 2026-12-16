---
type: PostgreSQL Table
title: public.survey_question_category
description: OFBiz content table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_question_category
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey_question_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_question_category_id` | character varying(20) | no |  | PK |  |
| `parent_category_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_category_id` references [survey_question_category](/tables/survey_question_category.md) (`survey_question_category_id`)

# Referenced by

* [survey_question](/tables/survey_question.md) via `survey_question_category_id`
* [survey_question_category](/tables/survey_question_category.md) via `parent_category_id`

# Examples

```sql
SELECT * FROM "public"."survey_question_category" LIMIT 10;
```
