---
type: PostgreSQL Table
title: public.shipment_time_estimate
description: OFBiz shipment table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_time_estimate
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_time_estimate

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_method_type_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `geo_id_to` | character varying(20) | no |  | PK |  |
| `geo_id_from` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `lead_time` | numeric(18,6) | yes |  |  |  |
| `lead_time_uom_id` | character varying(20) | yes |  | FK |  |
| `sequence_number` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `geo_id_from` references [geo](/tables/geo.md) (`geo_id`)
* `geo_id_to` references [geo](/tables/geo.md) (`geo_id`)
* `shipment_method_type_id, party_id, role_type_id` references [carrier_shipment_method](/tables/carrier_shipment_method.md) (`shipment_method_type_id, party_id, role_type_id`)
* `lead_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Examples

```sql
SELECT * FROM "public"."shipment_time_estimate" LIMIT 10;
```
