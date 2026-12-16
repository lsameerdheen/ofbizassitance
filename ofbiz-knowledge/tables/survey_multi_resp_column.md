---
type: PostgreSQL Table
title: public.survey_multi_resp_column
description: OFBiz content table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_multi_resp_column
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey_multi_resp_column

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_id` | character varying(20) | no |  | PK |  |
| `survey_multi_resp_id` | character varying(20) | no |  | PK |  |
| `survey_multi_resp_col_id` | character varying(20) | no |  | PK |  |
| `column_title` | character varying(100) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `survey_id, survey_multi_resp_id` references [survey_multi_resp](/tables/survey_multi_resp.md) (`survey_id, survey_multi_resp_id`)

# Examples

```sql
SELECT * FROM "public"."survey_multi_resp_column" LIMIT 10;
```
