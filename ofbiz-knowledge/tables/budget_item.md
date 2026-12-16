---
type: PostgreSQL Table
title: public.budget_item
description: OFBiz accounting table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/budget_item
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.budget_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `budget_id` | character varying(20) | no |  | PK |  |
| `budget_item_seq_id` | character varying(20) | no |  | PK |  |
| `budget_item_type_id` | character varying(20) | yes |  | FK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `purpose` | character varying(255) | yes |  |  |  |
| `justification` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `budget_id` references [budget](/tables/budget.md) (`budget_id`)
* `budget_item_type_id` references [budget_item_type](/tables/budget_item_type.md) (`budget_item_type_id`)

# Referenced by

* [budget_item_attribute](/tables/budget_item_attribute.md) via `budget_id, budget_item_seq_id`
* [budget_revision_impact](/tables/budget_revision_impact.md) via `budget_id, budget_item_seq_id`
* [budget_scenario_application](/tables/budget_scenario_application.md) via `budget_id, budget_item_seq_id`
* [requirement_budget_allocation](/tables/requirement_budget_allocation.md) via `budget_id, budget_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."budget_item" LIMIT 10;
```
