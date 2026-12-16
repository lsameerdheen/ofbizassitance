---
type: PostgreSQL Table
title: public.tech_data_calendar
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tech_data_calendar
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.tech_data_calendar

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `calendar_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `calendar_week_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `calendar_week_id` references [tech_data_calendar_week](/tables/tech_data_calendar_week.md) (`calendar_week_id`)

# Referenced by

* [fixed_asset](/tables/fixed_asset.md) via `calendar_id`
* [tech_data_calendar_exc_day](/tables/tech_data_calendar_exc_day.md) via `calendar_id`
* [tech_data_calendar_exc_week](/tables/tech_data_calendar_exc_week.md) via `calendar_id`

# Examples

```sql
SELECT * FROM "public"."tech_data_calendar" LIMIT 10;
```
