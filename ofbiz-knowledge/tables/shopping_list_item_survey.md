---
type: PostgreSQL Table
title: public.shopping_list_item_survey
description: OFBiz order table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shopping_list_item_survey
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.shopping_list_item_survey

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shopping_list_id` | character varying(20) | no |  | PK |  |
| `shopping_list_item_seq_id` | character varying(20) | no |  | PK |  |
| `survey_response_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shopping_list_id, shopping_list_item_seq_id` references [shopping_list_item](/tables/shopping_list_item.md) (`shopping_list_id, shopping_list_item_seq_id`)
* `shopping_list_id` references [shopping_list](/tables/shopping_list.md) (`shopping_list_id`)
* `survey_response_id` references [survey_response](/tables/survey_response.md) (`survey_response_id`)

# Examples

```sql
SELECT * FROM "public"."shopping_list_item_survey" LIMIT 10;
```
