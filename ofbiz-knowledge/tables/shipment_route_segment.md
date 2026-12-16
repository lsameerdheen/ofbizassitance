---
type: PostgreSQL Table
title: public.shipment_route_segment
description: OFBiz shipment table with 40 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_route_segment
tags: [ofbiz, shipment, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: true
classified_by: rules
---

# public.shipment_route_segment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_route_segment_id` | character varying(20) | no |  | PK |  |
| `delivery_id` | character varying(20) | yes |  | FK |  |
| `origin_facility_id` | character varying(20) | yes |  | FK |  |
| `dest_facility_id` | character varying(20) | yes |  | FK |  |
| `origin_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `origin_telecom_number_id` | character varying(20) | yes |  | FK |  |
| `dest_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `dest_telecom_number_id` | character varying(20) | yes |  | FK |  |
| `carrier_party_id` | character varying(20) | yes |  | FK |  |
| `shipment_method_type_id` | character varying(20) | yes |  | FK |  |
| `carrier_service_status_id` | character varying(20) | yes |  | FK |  |
| `carrier_delivery_zone` | character varying(60) | yes |  |  |  |
| `carrier_restriction_codes` | character varying(60) | yes |  |  |  |
| `carrier_restriction_desc` | text | yes |  |  |  |
| `billing_weight` | numeric(18,6) | yes |  |  |  |
| `billing_weight_uom_id` | character varying(20) | yes |  | FK |  |
| `actual_transport_cost` | numeric(18,2) | yes |  |  |  |
| `actual_service_cost` | numeric(18,2) | yes |  |  |  |
| `actual_other_cost` | numeric(18,2) | yes |  |  |  |
| `actual_cost` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `actual_start_date` | timestamp with time zone | yes |  |  |  |
| `actual_arrival_date` | timestamp with time zone | yes |  |  |  |
| `estimated_start_date` | timestamp with time zone | yes |  |  |  |
| `estimated_arrival_date` | timestamp with time zone | yes |  |  |  |
| `tracking_id_number` | character varying(60) | yes |  |  |  |
| `tracking_digest` | text | yes |  |  |  |
| `updated_by_user_login_id` | character varying(255) | yes |  |  |  |
| `last_updated_date` | timestamp with time zone | yes |  |  |  |
| `home_delivery_type` | character varying(20) | yes |  |  |  |
| `home_delivery_date` | timestamp with time zone | yes |  |  |  |
| `third_party_account_number` | character varying(20) | yes |  |  |  |
| `third_party_postal_code` | character varying(20) | yes |  |  |  |
| `third_party_country_geo_code` | character varying(20) | yes |  |  |  |
| `ups_high_value_report` | bytea | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `billing_weight_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `carrier_service_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `carrier_party_id` references [party](/tables/party.md) (`party_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `delivery_id` references [delivery](/tables/delivery.md) (`delivery_id`)
* `dest_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `dest_contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `dest_telecom_number_id` references [telecom_number](/tables/telecom_number.md) (`contact_mech_id`)
* `origin_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `origin_contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `origin_telecom_number_id` references [telecom_number](/tables/telecom_number.md) (`contact_mech_id`)
* `shipment_method_type_id` references [shipment_method_type](/tables/shipment_method_type.md) (`shipment_method_type_id`)
* `shipment_id` references [shipment](/tables/shipment.md) (`shipment_id`)

# Referenced by

* [shipment_package_route_seg](/tables/shipment_package_route_seg.md) via `shipment_id, shipment_route_segment_id`

# Examples

```sql
SELECT * FROM "public"."shipment_route_segment" LIMIT 10;
```
