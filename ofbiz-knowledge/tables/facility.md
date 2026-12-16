---
type: PostgreSQL Table
title: public.facility
description: OFBiz facility_inventory table with 25 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/facility
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.facility

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `facility_id` | character varying(20) | no |  | PK |  |
| `facility_type_id` | character varying(20) | yes |  | FK |  |
| `parent_facility_id` | character varying(20) | yes |  | FK |  |
| `owner_party_id` | character varying(20) | yes |  | FK |  |
| `default_inventory_item_type_id` | character varying(20) | yes |  | FK |  |
| `facility_name` | character varying(100) | yes |  |  |  |
| `primary_facility_group_id` | character varying(20) | yes |  | FK |  |
| `facility_size` | numeric(18,6) | yes |  |  |  |
| `facility_size_uom_id` | character varying(20) | yes |  | FK |  |
| `product_store_id` | character varying(20) | yes |  |  |  |
| `default_days_to_ship` | numeric(20,0) | yes |  |  |  |
| `opened_date` | timestamp with time zone | yes |  |  |  |
| `closed_date` | timestamp with time zone | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `default_dimension_uom_id` | character varying(20) | yes |  | FK |  |
| `default_weight_uom_id` | character varying(20) | yes |  | FK |  |
| `geo_point_id` | character varying(20) | yes |  | FK |  |
| `facility_level` | numeric(20,0) | yes |  |  |  |
| `auto_reserve_prun` | character(1) | yes |  |  |  |
| `allow_inventory_reallocation` | character(1) | yes |  |  |  |
| `reconcile_prun_backorders` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `default_dimension_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `default_weight_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `default_inventory_item_type_id` references [inventory_item_type](/tables/inventory_item_type.md) (`inventory_item_type_id`)
* `facility_type_id` references [facility_type](/tables/facility_type.md) (`facility_type_id`)
* `geo_point_id` references [geo_point](/tables/geo_point.md) (`geo_point_id`)
* `owner_party_id` references [party](/tables/party.md) (`party_id`)
* `parent_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `primary_facility_group_id` references [facility_group](/tables/facility_group.md) (`facility_group_id`)
* `facility_size_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [agreement_facility_appl](/tables/agreement_facility_appl.md) via `facility_id`
* [container](/tables/container.md) via `facility_id`
* [delivery](/tables/delivery.md) via `dest_facility_id`
* [delivery](/tables/delivery.md) via `origin_facility_id`
* [facility](/tables/facility.md) via `parent_facility_id`
* [facility_attribute](/tables/facility_attribute.md) via `facility_id`
* [facility_calendar](/tables/facility_calendar.md) via `facility_id`
* [facility_carrier_shipment](/tables/facility_carrier_shipment.md) via `facility_id`
* [facility_contact_mech](/tables/facility_contact_mech.md) via `facility_id`
* [facility_contact_mech_purpose](/tables/facility_contact_mech_purpose.md) via `facility_id`
* [facility_content](/tables/facility_content.md) via `facility_id`
* [facility_group_member](/tables/facility_group_member.md) via `facility_id`
* [facility_location](/tables/facility_location.md) via `facility_id`
* [facility_party](/tables/facility_party.md) via `facility_id`
* [fixed_asset](/tables/fixed_asset.md) via `located_at_facility_id`
* [inventory_item](/tables/inventory_item.md) via `facility_id`
* [inventory_transfer](/tables/inventory_transfer.md) via `facility_id`
* [inventory_transfer](/tables/inventory_transfer.md) via `facility_id_to`
* [mrp_event](/tables/mrp_event.md) via `facility_id`
* [mrp_run_log](/tables/mrp_run_log.md) via `facility_id`
* [order_header](/tables/order_header.md) via `origin_facility_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `facility_id`
* [order_summary_entry](/tables/order_summary_entry.md) via `facility_id`
* [picklist](/tables/picklist.md) via `facility_id`
* [prod_catalog_inv_facility](/tables/prod_catalog_inv_facility.md) via `facility_id`
* [product](/tables/product.md) via `facility_id`
* [product_average_cost](/tables/product_average_cost.md) via `facility_id`
* [product_facility](/tables/product_facility.md) via `facility_id`
* [product_facility_assoc](/tables/product_facility_assoc.md) via `facility_id`
* [product_facility_assoc](/tables/product_facility_assoc.md) via `facility_id_to`
* [product_store](/tables/product_store.md) via `inventory_facility_id`
* [product_store_facility](/tables/product_store_facility.md) via `facility_id`
* [reorder_guideline](/tables/reorder_guideline.md) via `facility_id`
* [requirement](/tables/requirement.md) via `facility_id`
* [return_header](/tables/return_header.md) via `destination_facility_id`
* [shipment](/tables/shipment.md) via `destination_facility_id`
* [shipment](/tables/shipment.md) via `origin_facility_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `dest_facility_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `origin_facility_id`
* [work_effort](/tables/work_effort.md) via `facility_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `facility_id`

# Examples

```sql
SELECT * FROM "public"."facility" LIMIT 10;
```
