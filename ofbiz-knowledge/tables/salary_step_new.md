---
type: PostgreSQL Table
title: public.salary_step_new
description: OFBiz humanres table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/salary_step_new
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.salary_step_new

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `salary_step_seq_id` | character varying(20) | no |  | PK |  |
| `pay_grade_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `date_modified` | timestamp with time zone | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `pay_grade_id` references [pay_grade](/tables/pay_grade.md) (`pay_grade_id`)

# Examples

```sql
SELECT * FROM "public"."salary_step_new" LIMIT 10;
```
