---
type: PostgreSQL Table
title: public.product_store_survey_appl
description: OFBiz product table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_survey_appl
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_store_survey_appl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_survey_id` | character varying(20) | no |  | PK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `survey_appl_type_id` | character varying(20) | yes |  | FK |  |
| `group_name` | character varying(100) | yes |  |  |  |
| `survey_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  |  |  |
| `product_category_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `survey_template` | character varying(255) | yes |  |  |  |
| `result_template` | character varying(255) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `survey_appl_type_id` references [survey_appl_type](/tables/survey_appl_type.md) (`survey_appl_type_id`)
* `survey_id` references [survey](/tables/survey.md) (`survey_id`)

# Referenced by

* [work_effort_survey_appl](/tables/work_effort_survey_appl.md) via `survey_id`

# Examples

```sql
SELECT * FROM "public"."product_store_survey_appl" LIMIT 10;
```
