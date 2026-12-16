---
type: PostgreSQL Table
title: public.survey_multi_resp
description: OFBiz content table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_multi_resp
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey_multi_resp

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_id` | character varying(20) | no |  | PK |  |
| `survey_multi_resp_id` | character varying(20) | no |  | PK |  |
| `multi_resp_title` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `survey_id` references [survey](/tables/survey.md) (`survey_id`)

# Referenced by

* [survey_multi_resp_column](/tables/survey_multi_resp_column.md) via `survey_id, survey_multi_resp_id`

# Examples

```sql
SELECT * FROM "public"."survey_multi_resp" LIMIT 10;
```
