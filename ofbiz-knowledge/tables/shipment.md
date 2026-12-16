---
type: PostgreSQL Table
title: public.shipment
description: OFBiz shipment table with 34 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment
tags: [ofbiz, shipment, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: true
classified_by: rules
---

# public.shipment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_type_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `primary_order_id` | character varying(20) | yes |  | FK |  |
| `primary_return_id` | character varying(20) | yes |  | FK |  |
| `primary_ship_group_seq_id` | character varying(20) | yes |  |  |  |
| `picklist_bin_id` | character varying(20) | yes |  | FK |  |
| `estimated_ready_date` | timestamp with time zone | yes |  |  |  |
| `estimated_ship_date` | timestamp with time zone | yes |  |  |  |
| `estimated_ship_work_eff_id` | character varying(20) | yes |  | FK |  |
| `estimated_arrival_date` | timestamp with time zone | yes |  |  |  |
| `estimated_arrival_work_eff_id` | character varying(20) | yes |  | FK |  |
| `latest_cancel_date` | timestamp with time zone | yes |  |  |  |
| `estimated_ship_cost` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `handling_instructions` | character varying(255) | yes |  |  |  |
| `origin_facility_id` | character varying(20) | yes |  | FK |  |
| `destination_facility_id` | character varying(20) | yes |  | FK |  |
| `origin_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `origin_telecom_number_id` | character varying(20) | yes |  | FK |  |
| `destination_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `destination_telecom_number_id` | character varying(20) | yes |  | FK |  |
| `party_id_to` | character varying(20) | yes |  | FK |  |
| `party_id_from` | character varying(20) | yes |  | FK |  |
| `additional_shipping_charge` | numeric(18,2) | yes |  |  |  |
| `addtl_shipping_charge_desc` | character varying(255) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `destination_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `destination_contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `destination_telecom_number_id` references [telecom_number](/tables/telecom_number.md) (`contact_mech_id`)
* `estimated_arrival_work_eff_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `estimated_ship_work_eff_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `origin_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `origin_contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `origin_telecom_number_id` references [telecom_number](/tables/telecom_number.md) (`contact_mech_id`)
* `picklist_bin_id` references [picklist_bin](/tables/picklist_bin.md) (`picklist_bin_id`)
* `primary_order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `primary_return_id` references [return_header](/tables/return_header.md) (`return_id`)
* `party_id_from` references [party](/tables/party.md) (`party_id`)
* `party_id_to` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `shipment_type_id` references [shipment_type](/tables/shipment_type.md) (`shipment_type_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `shipment_id`
* [order_shipment](/tables/order_shipment.md) via `shipment_id`
* [return_item_shipment](/tables/return_item_shipment.md) via `shipment_id`
* [shipment_attribute](/tables/shipment_attribute.md) via `shipment_id`
* [shipment_contact_mech](/tables/shipment_contact_mech.md) via `shipment_id`
* [shipment_item](/tables/shipment_item.md) via `shipment_id`
* [shipment_package](/tables/shipment_package.md) via `shipment_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `shipment_id`
* [shipment_status](/tables/shipment_status.md) via `shipment_id`

# Examples

```sql
SELECT * FROM "public"."shipment" LIMIT 10;
```
