---
type: PostgreSQL Table
title: public.cost_component_type
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cost_component_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cost_component_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cost_component_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [cost_component_type](/tables/cost_component_type.md) (`cost_component_type_id`)

# Referenced by

* [cost_component](/tables/cost_component.md) via `cost_component_type_id`
* [cost_component_type](/tables/cost_component_type.md) via `parent_type_id`
* [cost_component_type_attr](/tables/cost_component_type_attr.md) via `cost_component_type_id`
* [product_cost_component_calc](/tables/product_cost_component_calc.md) via `cost_component_type_id`
* [work_effort_cost_calc](/tables/work_effort_cost_calc.md) via `cost_component_type_id`

# Examples

```sql
SELECT * FROM "public"."cost_component_type" LIMIT 10;
```
