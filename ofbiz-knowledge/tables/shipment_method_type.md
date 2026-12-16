---
type: PostgreSQL Table
title: public.shipment_method_type
description: OFBiz shipment table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_method_type
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
row_estimate: 52
---

# public.shipment_method_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_method_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [carrier_shipment_method](/tables/carrier_shipment_method.md) via `shipment_method_type_id`
* [facility_carrier_shipment](/tables/facility_carrier_shipment.md) via `shipment_method_type_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `shipment_method_type_id`
* [picklist](/tables/picklist.md) via `shipment_method_type_id`
* [product_store_shipment_meth](/tables/product_store_shipment_meth.md) via `shipment_method_type_id`
* [product_store_vendor_shipment](/tables/product_store_vendor_shipment.md) via `shipment_method_type_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `shipment_method_type_id`

# Examples

```sql
SELECT * FROM "public"."shipment_method_type" LIMIT 10;
```
