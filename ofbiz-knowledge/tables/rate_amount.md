---
type: PostgreSQL Table
title: public.rate_amount
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/rate_amount
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.rate_amount

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `rate_type_id` | character varying(20) | no |  | PK |  |
| `rate_currency_uom_id` | character varying(20) | no |  | PK |  |
| `period_type_id` | character varying(20) | no |  | PK |  |
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `empl_position_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `rate_amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `empl_position_type_id` references [empl_position_type](/tables/empl_position_type.md) (`empl_position_type_id`)
* `period_type_id` references [period_type](/tables/period_type.md) (`period_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `rate_currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `rate_type_id` references [rate_type](/tables/rate_type.md) (`rate_type_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."rate_amount" LIMIT 10;
```
