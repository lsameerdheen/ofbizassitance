---
type: PostgreSQL Table
title: public.recurrence_info
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/recurrence_info
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.recurrence_info

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `recurrence_info_id` | character varying(20) | no |  | PK |  |
| `start_date_time` | timestamp with time zone | yes |  |  |  |
| `exception_date_times` | text | yes |  |  |  |
| `recurrence_date_times` | text | yes |  |  |  |
| `exception_rule_id` | character varying(20) | yes |  | FK |  |
| `recurrence_rule_id` | character varying(20) | yes |  | FK |  |
| `recurrence_count` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `exception_rule_id` references [recurrence_rule](/tables/recurrence_rule.md) (`recurrence_rule_id`)
* `recurrence_rule_id` references [recurrence_rule](/tables/recurrence_rule.md) (`recurrence_rule_id`)

# Referenced by

* [invoice](/tables/invoice.md) via `recurrence_info_id`
* [job_sandbox](/tables/job_sandbox.md) via `recurrence_info_id`
* [product_assoc](/tables/product_assoc.md) via `recurrence_info_id`
* [shopping_list](/tables/shopping_list.md) via `recurrence_info_id`
* [work_effort](/tables/work_effort.md) via `recurrence_info_id`

# Examples

```sql
SELECT * FROM "public"."recurrence_info" LIMIT 10;
```
