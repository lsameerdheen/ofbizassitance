---
type: PostgreSQL Table
title: public.survey_response
description: OFBiz content table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_response
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey_response

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_response_id` | character varying(20) | no |  | PK |  |
| `survey_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  |  |  |
| `response_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `reference_id` | character varying(255) | yes |  |  |  |
| `general_feedback` | text | yes |  |  |  |
| `order_id` | character varying(20) | yes |  |  |  |
| `order_item_seq_id` | character varying(20) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `survey_id` references [survey](/tables/survey.md) (`survey_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [data_resource](/tables/data_resource.md) via `survey_response_id`
* [gift_card_fulfillment](/tables/gift_card_fulfillment.md) via `survey_response_id`
* [shopping_list_item_survey](/tables/shopping_list_item_survey.md) via `survey_response_id`
* [survey_response_answer](/tables/survey_response_answer.md) via `survey_response_id`

# Examples

```sql
SELECT * FROM "public"."survey_response" LIMIT 10;
```
