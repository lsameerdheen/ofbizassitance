---
type: PostgreSQL Table
title: public.fixed_asset
description: OFBiz accounting table with 29 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `fixed_asset_type_id` | character varying(20) | yes |  | FK |  |
| `parent_fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `instance_of_product_id` | character varying(20) | yes |  | FK |  |
| `class_enum_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_name` | character varying(100) | yes |  |  |  |
| `acquire_order_id` | character varying(20) | yes |  | FK |  |
| `acquire_order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `date_acquired` | timestamp with time zone | yes |  |  |  |
| `date_last_serviced` | timestamp with time zone | yes |  |  |  |
| `date_next_service` | timestamp with time zone | yes |  |  |  |
| `expected_end_of_life` | date | yes |  |  |  |
| `actual_end_of_life` | date | yes |  |  |  |
| `production_capacity` | numeric(18,6) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `calendar_id` | character varying(20) | yes |  | FK |  |
| `serial_number` | character varying(255) | yes |  |  |  |
| `located_at_facility_id` | character varying(20) | yes |  | FK |  |
| `located_at_location_seq_id` | character varying(20) | yes |  |  |  |
| `salvage_value` | numeric(18,2) | yes |  |  |  |
| `depreciation` | numeric(18,2) | yes |  |  |  |
| `purchase_cost` | numeric(18,2) | yes |  |  |  |
| `purchase_cost_uom_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `calendar_id` references [tech_data_calendar](/tables/tech_data_calendar.md) (`calendar_id`)
* `class_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `located_at_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `instance_of_product_id` references [product](/tables/product.md) (`product_id`)
* `acquire_order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `acquire_order_id, acquire_order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `parent_fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `fixed_asset_type_id` references [fixed_asset_type](/tables/fixed_asset_type.md) (`fixed_asset_type_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [accommodation_map](/tables/accommodation_map.md) via `fixed_asset_id`
* [accommodation_spot](/tables/accommodation_spot.md) via `fixed_asset_id`
* [acctg_trans](/tables/acctg_trans.md) via `fixed_asset_id`
* [cost_component](/tables/cost_component.md) via `fixed_asset_id`
* [delivery](/tables/delivery.md) via `fixed_asset_id`
* [fixed_asset](/tables/fixed_asset.md) via `parent_fixed_asset_id`
* [fixed_asset_attribute](/tables/fixed_asset_attribute.md) via `fixed_asset_id`
* [fixed_asset_dep_method](/tables/fixed_asset_dep_method.md) via `fixed_asset_id`
* [fixed_asset_geo_point](/tables/fixed_asset_geo_point.md) via `fixed_asset_id`
* [fixed_asset_ident](/tables/fixed_asset_ident.md) via `fixed_asset_id`
* [fixed_asset_maint](/tables/fixed_asset_maint.md) via `fixed_asset_id`
* [fixed_asset_maint_order](/tables/fixed_asset_maint_order.md) via `fixed_asset_id`
* [fixed_asset_product](/tables/fixed_asset_product.md) via `fixed_asset_id`
* [fixed_asset_registration](/tables/fixed_asset_registration.md) via `fixed_asset_id`
* [fixed_asset_std_cost](/tables/fixed_asset_std_cost.md) via `fixed_asset_id`
* [inventory_item](/tables/inventory_item.md) via `fixed_asset_id`
* [party_fixed_asset_assignment](/tables/party_fixed_asset_assignment.md) via `fixed_asset_id`
* [requirement](/tables/requirement.md) via `fixed_asset_id`
* [work_effort](/tables/work_effort.md) via `fixed_asset_id`
* [work_effort_fixed_asset_assign](/tables/work_effort_fixed_asset_assign.md) via `fixed_asset_id`

# Examples

```sql
SELECT * FROM "public"."fixed_asset" LIMIT 10;
```
