---
type: PostgreSQL Table
title: public.empl_position
description: OFBiz humanres table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/empl_position
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.empl_position

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `empl_position_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `budget_id` | character varying(20) | yes |  |  |  |
| `budget_item_seq_id` | character varying(20) | yes |  |  |  |
| `empl_position_type_id` | character varying(20) | yes |  |  |  |
| `estimated_from_date` | timestamp with time zone | yes |  |  |  |
| `estimated_thru_date` | timestamp with time zone | yes |  |  |  |
| `salary_flag` | character(1) | yes |  |  |  |
| `exempt_flag` | character(1) | yes |  |  |  |
| `fulltime_flag` | character(1) | yes |  |  |  |
| `temporary_flag` | character(1) | yes |  |  |  |
| `actual_from_date` | timestamp with time zone | yes |  |  |  |
| `actual_thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [empl_position_fulfillment](/tables/empl_position_fulfillment.md) via `empl_position_id`
* [empl_position_reporting_struct](/tables/empl_position_reporting_struct.md) via `empl_position_id_managed_by`
* [empl_position_reporting_struct](/tables/empl_position_reporting_struct.md) via `empl_position_id_reporting_to`
* [empl_position_responsibility](/tables/empl_position_responsibility.md) via `empl_position_id`

# Examples

```sql
SELECT * FROM "public"."empl_position" LIMIT 10;
```
