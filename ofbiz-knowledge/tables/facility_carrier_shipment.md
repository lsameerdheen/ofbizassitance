---
type: PostgreSQL Table
title: public.facility_carrier_shipment
description: OFBiz facility_inventory table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/facility_carrier_shipment
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.facility_carrier_shipment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `facility_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `shipment_method_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shipment_method_type_id, party_id, role_type_id` references [carrier_shipment_method](/tables/carrier_shipment_method.md) (`shipment_method_type_id, party_id, role_type_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `shipment_method_type_id` references [shipment_method_type](/tables/shipment_method_type.md) (`shipment_method_type_id`)

# Examples

```sql
SELECT * FROM "public"."facility_carrier_shipment" LIMIT 10;
```
