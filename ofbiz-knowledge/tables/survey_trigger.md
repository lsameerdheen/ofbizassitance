---
type: PostgreSQL Table
title: public.survey_trigger
description: OFBiz content table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/survey_trigger
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.survey_trigger

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `survey_id` | character varying(20) | no |  | PK |  |
| `survey_appl_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `survey_id` references [survey](/tables/survey.md) (`survey_id`)
* `survey_appl_type_id` references [survey_appl_type](/tables/survey_appl_type.md) (`survey_appl_type_id`)

# Examples

```sql
SELECT * FROM "public"."survey_trigger" LIMIT 10;
```
