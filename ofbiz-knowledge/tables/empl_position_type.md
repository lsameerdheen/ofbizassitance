---
type: PostgreSQL Table
title: public.empl_position_type
description: OFBiz humanres table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/empl_position_type
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.empl_position_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `empl_position_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [empl_position_type](/tables/empl_position_type.md) (`empl_position_type_id`)

# Referenced by

* [empl_position_type](/tables/empl_position_type.md) via `parent_type_id`
* [empl_position_type_class](/tables/empl_position_type_class.md) via `empl_position_type_id`
* [empl_position_type_rate_new](/tables/empl_position_type_rate_new.md) via `empl_position_type_id`
* [rate_amount](/tables/rate_amount.md) via `empl_position_type_id`
* [valid_responsibility](/tables/valid_responsibility.md) via `empl_position_type_id`

# Examples

```sql
SELECT * FROM "public"."empl_position_type" LIMIT 10;
```
