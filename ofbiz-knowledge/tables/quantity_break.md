---
type: PostgreSQL Table
title: public.quantity_break
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quantity_break
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.quantity_break

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `quantity_break_id` | character varying(20) | no |  | PK |  |
| `quantity_break_type_id` | character varying(20) | yes |  | FK |  |
| `from_quantity` | numeric(18,6) | yes |  |  |  |
| `thru_quantity` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `quantity_break_type_id` references [quantity_break_type](/tables/quantity_break_type.md) (`quantity_break_type_id`)

# Referenced by

* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `price_break_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `quantity_break_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `weight_break_id`

# Examples

```sql
SELECT * FROM "public"."quantity_break" LIMIT 10;
```
