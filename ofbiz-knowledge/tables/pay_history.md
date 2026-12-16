---
type: PostgreSQL Table
title: public.pay_history
description: OFBiz humanres table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/pay_history
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.pay_history

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `role_type_id_from` | character varying(20) | no |  | PK |  |
| `role_type_id_to` | character varying(20) | no |  | PK |  |
| `party_id_from` | character varying(20) | no |  | PK |  |
| `party_id_to` | character varying(20) | no |  | PK |  |
| `empl_from_date` | timestamp with time zone | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `salary_step_seq_id` | character varying(20) | yes |  |  |  |
| `pay_grade_id` | character varying(20) | yes |  | FK |  |
| `period_type_id` | character varying(20) | yes |  | FK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `role_type_id_from, role_type_id_to, party_id_from, party_id_to, empl_from_date` references [employment](/tables/employment.md) (`role_type_id_from, role_type_id_to, party_id_from, party_id_to, from_date`)
* `period_type_id` references [period_type](/tables/period_type.md) (`period_type_id`)
* `pay_grade_id` references [pay_grade](/tables/pay_grade.md) (`pay_grade_id`)

# Examples

```sql
SELECT * FROM "public"."pay_history" LIMIT 10;
```
