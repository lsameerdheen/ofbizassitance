---
type: PostgreSQL Table
title: public.recurrence_rule
description: OFBiz other table with 20 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/recurrence_rule
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.recurrence_rule

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `recurrence_rule_id` | character varying(20) | no |  | PK |  |
| `frequency` | character varying(60) | yes |  |  |  |
| `until_date_time` | timestamp with time zone | yes |  |  |  |
| `count_number` | numeric(20,0) | yes |  |  |  |
| `interval_number` | numeric(20,0) | yes |  |  |  |
| `by_second_list` | text | yes |  |  |  |
| `by_minute_list` | text | yes |  |  |  |
| `by_hour_list` | text | yes |  |  |  |
| `by_day_list` | text | yes |  |  |  |
| `by_month_day_list` | text | yes |  |  |  |
| `by_year_day_list` | text | yes |  |  |  |
| `by_week_no_list` | text | yes |  |  |  |
| `by_month_list` | text | yes |  |  |  |
| `by_set_pos_list` | text | yes |  |  |  |
| `week_start` | character varying(60) | yes |  |  |  |
| `x_name` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [recurrence_info](/tables/recurrence_info.md) via `exception_rule_id`
* [recurrence_info](/tables/recurrence_info.md) via `recurrence_rule_id`

# Examples

```sql
SELECT * FROM "public"."recurrence_rule" LIMIT 10;
```
