---
type: PostgreSQL Table
title: public.cost_component
description: OFBiz other table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cost_component
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cost_component

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cost_component_id` | character varying(20) | no |  | PK |  |
| `cost_component_type_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `product_feature_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `geo_id` | character varying(20) | yes |  | FK |  |
| `work_effort_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `cost_component_calc_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `cost` | numeric(18,6) | yes |  |  |  |
| `cost_uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cost_component_calc_id` references [cost_component_calc](/tables/cost_component_calc.md) (`cost_component_calc_id`)
* `cost_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `cost_component_type_id` references [cost_component_type](/tables/cost_component_type.md) (`cost_component_type_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Referenced by

* [cost_component_attribute](/tables/cost_component_attribute.md) via `cost_component_id`

# Examples

```sql
SELECT * FROM "public"."cost_component" LIMIT 10;
```
