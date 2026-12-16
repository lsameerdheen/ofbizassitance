---
type: PostgreSQL Table
title: public.cost_component_calc
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cost_component_calc
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cost_component_calc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cost_component_calc_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `cost_gl_account_type_id` | character varying(20) | yes |  | FK |  |
| `offsetting_gl_account_type_id` | character varying(20) | yes |  | FK |  |
| `fixed_cost` | numeric(18,2) | yes |  |  |  |
| `variable_cost` | numeric(18,2) | yes |  |  |  |
| `per_milli_second` | numeric(20,0) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `cost_custom_method_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cost_gl_account_type_id` references [gl_account_type](/tables/gl_account_type.md) (`gl_account_type_id`)
* `cost_custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `offsetting_gl_account_type_id` references [gl_account_type](/tables/gl_account_type.md) (`gl_account_type_id`)

# Referenced by

* [cost_component](/tables/cost_component.md) via `cost_component_calc_id`
* [product_cost_component_calc](/tables/product_cost_component_calc.md) via `cost_component_calc_id`
* [work_effort_cost_calc](/tables/work_effort_cost_calc.md) via `cost_component_calc_id`

# Examples

```sql
SELECT * FROM "public"."cost_component_calc" LIMIT 10;
```
