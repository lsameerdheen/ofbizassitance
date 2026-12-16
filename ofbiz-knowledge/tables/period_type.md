---
type: PostgreSQL Table
title: public.period_type
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/period_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.period_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `period_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `period_length` | numeric(20,0) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [custom_time_period](/tables/custom_time_period.md) via `period_type_id`
* [pay_history](/tables/pay_history.md) via `period_type_id`
* [rate_amount](/tables/rate_amount.md) via `period_type_id`

# Examples

```sql
SELECT * FROM "public"."period_type" LIMIT 10;
```
