---
type: PostgreSQL Table
title: public.carrier_shipment_method
description: OFBiz shipment table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/carrier_shipment_method
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
row_estimate: 61
---

# public.carrier_shipment_method

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_method_type_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `sequence_number` | numeric(20,0) | yes |  |  |  |
| `carrier_service_code` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `shipment_method_type_id` references [shipment_method_type](/tables/shipment_method_type.md) (`shipment_method_type_id`)

# Referenced by

* [facility_carrier_shipment](/tables/facility_carrier_shipment.md) via `shipment_method_type_id, party_id, role_type_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `shipment_method_type_id, carrier_party_id, carrier_role_type_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `shipment_method_type_id, carrier_party_id, carrier_role_type_id`
* [shipment_time_estimate](/tables/shipment_time_estimate.md) via `shipment_method_type_id, party_id, role_type_id`
* [shopping_list](/tables/shopping_list.md) via `shipment_method_type_id, carrier_party_id, carrier_role_type_id`

# Examples

```sql
SELECT * FROM "public"."carrier_shipment_method" LIMIT 10;
```
