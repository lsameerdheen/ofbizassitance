---
type: PostgreSQL Table
title: public.custom_time_period
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/custom_time_period
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 54
---

# public.custom_time_period

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `custom_time_period_id` | character varying(20) | no |  | PK |  |
| `parent_period_id` | character varying(20) | yes |  | FK |  |
| `period_type_id` | character varying(20) | yes |  | FK |  |
| `period_num` | numeric(20,0) | yes |  |  |  |
| `period_name` | character varying(100) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `is_closed` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `organization_party_id` | character varying(20) | yes |  | FK |  |

# Relationships

* `parent_period_id` references [custom_time_period](/tables/custom_time_period.md) (`custom_time_period_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `period_type_id` references [period_type](/tables/period_type.md) (`period_type_id`)

# Referenced by

* [budget](/tables/budget.md) via `custom_time_period_id`
* [custom_time_period](/tables/custom_time_period.md) via `parent_period_id`
* [gl_account_history](/tables/gl_account_history.md) via `custom_time_period_id`
* [sales_forecast](/tables/sales_forecast.md) via `custom_time_period_id`
* [sales_forecast_history](/tables/sales_forecast_history.md) via `custom_time_period_id`

# Examples

```sql
SELECT * FROM "public"."custom_time_period" LIMIT 10;
```
