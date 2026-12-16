---
type: PostgreSQL Table
title: public.carrier_shipment_box_type
description: OFBiz shipment table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/carrier_shipment_box_type
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.carrier_shipment_box_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_box_type_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `packaging_type_code` | character varying(20) | yes |  |  |  |
| `oversize_code` | character varying(10) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `shipment_box_type_id` references [shipment_box_type](/tables/shipment_box_type.md) (`shipment_box_type_id`)

# Examples

```sql
SELECT * FROM "public"."carrier_shipment_box_type" LIMIT 10;
```
