---
type: PostgreSQL Table
title: public.sales_forecast
description: OFBiz other table with 19 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/sales_forecast
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.sales_forecast

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `sales_forecast_id` | character varying(20) | no |  | PK |  |
| `parent_sales_forecast_id` | character varying(20) | yes |  | FK |  |
| `organization_party_id` | character varying(20) | yes |  | FK |  |
| `internal_party_id` | character varying(20) | yes |  | FK |  |
| `custom_time_period_id` | character varying(20) | yes |  | FK |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `quota_amount` | numeric(18,2) | yes |  |  |  |
| `forecast_amount` | numeric(18,2) | yes |  |  |  |
| `best_case_amount` | numeric(18,2) | yes |  |  |  |
| `closed_amount` | numeric(18,2) | yes |  |  |  |
| `percent_of_quota_forecast` | numeric(18,6) | yes |  |  |  |
| `percent_of_quota_closed` | numeric(18,6) | yes |  |  |  |
| `pipeline_amount` | numeric(18,2) | yes |  |  |  |
| `created_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `modified_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `internal_party_id` references [party](/tables/party.md) (`party_id`)
* `modified_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `parent_sales_forecast_id` references [sales_forecast](/tables/sales_forecast.md) (`sales_forecast_id`)
* `custom_time_period_id` references [custom_time_period](/tables/custom_time_period.md) (`custom_time_period_id`)

# Referenced by

* [sales_forecast](/tables/sales_forecast.md) via `parent_sales_forecast_id`
* [sales_forecast_detail](/tables/sales_forecast_detail.md) via `sales_forecast_id`
* [sales_forecast_history](/tables/sales_forecast_history.md) via `sales_forecast_id`

# Examples

```sql
SELECT * FROM "public"."sales_forecast" LIMIT 10;
```
