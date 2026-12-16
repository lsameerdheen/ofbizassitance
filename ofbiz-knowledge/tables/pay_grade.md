---
type: PostgreSQL Table
title: public.pay_grade
description: OFBiz humanres table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/pay_grade
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.pay_grade

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `pay_grade_id` | character varying(20) | no |  | PK |  |
| `pay_grade_name` | character varying(100) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [pay_history](/tables/pay_history.md) via `pay_grade_id`
* [salary_step_new](/tables/salary_step_new.md) via `pay_grade_id`

# Examples

```sql
SELECT * FROM "public"."pay_grade" LIMIT 10;
```
