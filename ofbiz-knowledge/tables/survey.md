---
type: PostgreSQL Table
title: public.survey
description: OFBiz content table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_id` | character varying(20) | no |  | PK |  |
| `survey_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `submit_caption` | character varying(60) | yes |  |  |  |
| `response_service` | character varying(255) | yes |  |  |  |
| `is_anonymous` | character(1) | yes |  |  |  |
| `allow_multiple` | character(1) | yes |  |  |  |
| `allow_update` | character(1) | yes |  |  |  |
| `acro_form_content_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [data_resource](/tables/data_resource.md) via `survey_id`
* [product_store_fin_act_setting](/tables/product_store_fin_act_setting.md) via `purchase_survey_id`
* [product_store_survey_appl](/tables/product_store_survey_appl.md) via `survey_id`
* [survey_multi_resp](/tables/survey_multi_resp.md) via `survey_id`
* [survey_page](/tables/survey_page.md) via `survey_id`
* [survey_question_appl](/tables/survey_question_appl.md) via `survey_id`
* [survey_response](/tables/survey_response.md) via `survey_id`
* [survey_trigger](/tables/survey_trigger.md) via `survey_id`
* [work_effort_survey_appl](/tables/work_effort_survey_appl.md) via `survey_id`

# Examples

```sql
SELECT * FROM "public"."survey" LIMIT 10;
```
