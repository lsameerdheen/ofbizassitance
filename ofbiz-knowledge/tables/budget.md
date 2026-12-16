---
type: PostgreSQL Table
title: public.budget
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/budget
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.budget

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `budget_id` | character varying(20) | no |  | PK |  |
| `budget_type_id` | character varying(20) | yes |  | FK |  |
| `custom_time_period_id` | character varying(20) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `budget_type_id` references [budget_type](/tables/budget_type.md) (`budget_type_id`)
* `custom_time_period_id` references [custom_time_period](/tables/custom_time_period.md) (`custom_time_period_id`)

# Referenced by

* [budget_attribute](/tables/budget_attribute.md) via `budget_id`
* [budget_item](/tables/budget_item.md) via `budget_id`
* [budget_review](/tables/budget_review.md) via `budget_id`
* [budget_revision](/tables/budget_revision.md) via `budget_id`
* [budget_revision_impact](/tables/budget_revision_impact.md) via `budget_id`
* [budget_role](/tables/budget_role.md) via `budget_id`
* [budget_scenario_application](/tables/budget_scenario_application.md) via `budget_id`
* [budget_status](/tables/budget_status.md) via `budget_id`
* [payment_budget_allocation](/tables/payment_budget_allocation.md) via `budget_id`

# Examples

```sql
SELECT * FROM "public"."budget" LIMIT 10;
```
