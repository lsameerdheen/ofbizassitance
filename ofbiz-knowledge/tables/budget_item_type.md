---
type: PostgreSQL Table
title: public.budget_item_type
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/budget_item_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.budget_item_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `budget_item_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [budget_item_type](/tables/budget_item_type.md) (`budget_item_type_id`)

# Referenced by

* [budget_item](/tables/budget_item.md) via `budget_item_type_id`
* [budget_item_type](/tables/budget_item_type.md) via `parent_type_id`
* [budget_item_type_attr](/tables/budget_item_type_attr.md) via `budget_item_type_id`
* [budget_scenario_rule](/tables/budget_scenario_rule.md) via `budget_item_type_id`
* [gl_budget_xref](/tables/gl_budget_xref.md) via `budget_item_type_id`

# Examples

```sql
SELECT * FROM "public"."budget_item_type" LIMIT 10;
```
