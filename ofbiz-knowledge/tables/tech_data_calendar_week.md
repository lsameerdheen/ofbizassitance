---
type: PostgreSQL Table
title: public.tech_data_calendar_week
description: OFBiz other table with 20 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tech_data_calendar_week
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.tech_data_calendar_week

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `calendar_week_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `monday_start_time` | time without time zone | yes |  |  |  |
| `monday_capacity` | double precision | yes |  |  |  |
| `tuesday_start_time` | time without time zone | yes |  |  |  |
| `tuesday_capacity` | double precision | yes |  |  |  |
| `wednesday_start_time` | time without time zone | yes |  |  |  |
| `wednesday_capacity` | double precision | yes |  |  |  |
| `thursday_start_time` | time without time zone | yes |  |  |  |
| `thursday_capacity` | double precision | yes |  |  |  |
| `friday_start_time` | time without time zone | yes |  |  |  |
| `friday_capacity` | double precision | yes |  |  |  |
| `saturday_start_time` | time without time zone | yes |  |  |  |
| `saturday_capacity` | double precision | yes |  |  |  |
| `sunday_start_time` | time without time zone | yes |  |  |  |
| `sunday_capacity` | double precision | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [tech_data_calendar](/tables/tech_data_calendar.md) via `calendar_week_id`
* [tech_data_calendar_exc_week](/tables/tech_data_calendar_exc_week.md) via `calendar_week_id`

# Examples

```sql
SELECT * FROM "public"."tech_data_calendar_week" LIMIT 10;
```
