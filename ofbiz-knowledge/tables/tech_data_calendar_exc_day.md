---
type: PostgreSQL Table
title: public.tech_data_calendar_exc_day
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tech_data_calendar_exc_day
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.tech_data_calendar_exc_day

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `calendar_id` | character varying(20) | no |  | PK |  |
| `exception_date_start_time` | timestamp with time zone | no |  | PK |  |
| `exception_capacity` | numeric(18,6) | yes |  |  |  |
| `used_capacity` | numeric(18,6) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `calendar_id` references [tech_data_calendar](/tables/tech_data_calendar.md) (`calendar_id`)

# Examples

```sql
SELECT * FROM "public"."tech_data_calendar_exc_day" LIMIT 10;
```
