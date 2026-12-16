---
type: PostgreSQL Table
title: public.order_item_ship_group
description: OFBiz order table with 24 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_item_ship_group
tags: [ofbiz, order, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: true
classified_by: rules
---

# public.order_item_ship_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `ship_group_seq_id` | character varying(20) | no |  | PK |  |
| `shipment_method_type_id` | character varying(20) | yes |  | FK |  |
| `supplier_party_id` | character varying(20) | yes |  | FK |  |
| `supplier_agreement_id` | character varying(20) | yes |  | FK |  |
| `vendor_party_id` | character varying(20) | yes |  | FK |  |
| `carrier_party_id` | character varying(20) | yes |  | FK |  |
| `carrier_role_type_id` | character varying(20) | yes |  | FK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `telecom_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `tracking_number` | character varying(60) | yes |  |  |  |
| `shipping_instructions` | character varying(255) | yes |  |  |  |
| `may_split` | character(1) | yes |  |  |  |
| `gift_message` | character varying(255) | yes |  |  |  |
| `is_gift` | character(1) | yes |  |  |  |
| `ship_after_date` | timestamp with time zone | yes |  |  |  |
| `ship_by_date` | timestamp with time zone | yes |  |  |  |
| `estimated_ship_date` | timestamp with time zone | yes |  |  |  |
| `estimated_delivery_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `carrier_party_id, carrier_role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `carrier_party_id` references [party](/tables/party.md) (`party_id`)
* `shipment_method_type_id, carrier_party_id, carrier_role_type_id` references [carrier_shipment_method](/tables/carrier_shipment_method.md) (`shipment_method_type_id, party_id, role_type_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `supplier_agreement_id` references [agreement](/tables/agreement.md) (`agreement_id`)
* `shipment_method_type_id` references [shipment_method_type](/tables/shipment_method_type.md) (`shipment_method_type_id`)
* `supplier_party_id` references [party](/tables/party.md) (`party_id`)
* `telecom_contact_mech_id` references [telecom_number](/tables/telecom_number.md) (`contact_mech_id`)
* `telecom_contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `vendor_party_id` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [order_item_ship_group_assoc](/tables/order_item_ship_group_assoc.md) via `order_id, ship_group_seq_id`
* [picklist_bin](/tables/picklist_bin.md) via `primary_order_id, primary_ship_group_seq_id`
* [picklist_item](/tables/picklist_item.md) via `order_id, ship_group_seq_id`

# Examples

```sql
SELECT * FROM "public"."order_item_ship_group" LIMIT 10;
```
