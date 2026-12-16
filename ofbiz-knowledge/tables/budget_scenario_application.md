---
type: PostgreSQL Table
title: public.budget_scenario_application
description: OFBiz accounting table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/budget_scenario_application
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.budget_scenario_application

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `budget_scenario_applic_id` | character varying(20) | no |  | PK |  |
| `budget_scenario_id` | character varying(20) | no |  | PK |  |
| `budget_id` | character varying(20) | yes |  | FK |  |
| `budget_item_seq_id` | character varying(20) | yes |  | FK |  |
| `amount_change` | numeric(18,2) | yes |  |  |  |
| `percentage_change` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `budget_id` references [budget](/tables/budget.md) (`budget_id`)
* `budget_id, budget_item_seq_id` references [budget_item](/tables/budget_item.md) (`budget_id, budget_item_seq_id`)
* `budget_scenario_id` references [budget_scenario](/tables/budget_scenario.md) (`budget_scenario_id`)

# Examples

```sql
SELECT * FROM "public"."budget_scenario_application" LIMIT 10;
```
