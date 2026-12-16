---
type: PostgreSQL Table
title: public.shipment_cost_estimate
description: OFBiz shipment table with 32 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_cost_estimate
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_cost_estimate

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_cost_estimate_id` | character varying(20) | no |  | PK |  |
| `shipment_method_type_id` | character varying(20) | yes |  | FK |  |
| `carrier_party_id` | character varying(20) | yes |  | FK |  |
| `carrier_role_type_id` | character varying(20) | yes |  | FK |  |
| `product_store_ship_meth_id` | character varying(20) | yes |  | FK |  |
| `product_store_id` | character varying(20) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `geo_id_to` | character varying(20) | yes |  | FK |  |
| `geo_id_from` | character varying(20) | yes |  | FK |  |
| `weight_break_id` | character varying(20) | yes |  | FK |  |
| `weight_uom_id` | character varying(20) | yes |  | FK |  |
| `weight_unit_price` | numeric(18,2) | yes |  |  |  |
| `quantity_break_id` | character varying(20) | yes |  | FK |  |
| `quantity_uom_id` | character varying(20) | yes |  | FK |  |
| `quantity_unit_price` | numeric(18,2) | yes |  |  |  |
| `price_break_id` | character varying(20) | yes |  | FK |  |
| `price_uom_id` | character varying(20) | yes |  | FK |  |
| `price_unit_price` | numeric(18,2) | yes |  |  |  |
| `order_flat_price` | numeric(18,2) | yes |  |  |  |
| `order_price_percent` | numeric(18,6) | yes |  |  |  |
| `order_item_flat_price` | numeric(18,2) | yes |  |  |  |
| `shipping_price_percent` | numeric(18,6) | yes |  |  |  |
| `product_feature_group_id` | character varying(20) | yes |  |  |  |
| `oversize_unit` | numeric(18,6) | yes |  |  |  |
| `oversize_price` | numeric(18,2) | yes |  |  |  |
| `feature_percent` | numeric(18,6) | yes |  |  |  |
| `feature_price` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shipment_method_type_id, carrier_party_id, carrier_role_type_id` references [carrier_shipment_method](/tables/carrier_shipment_method.md) (`shipment_method_type_id, party_id, role_type_id`)
* `geo_id_from` references [geo](/tables/geo.md) (`geo_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `price_break_id` references [quantity_break](/tables/quantity_break.md) (`quantity_break_id`)
* `price_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `quantity_break_id` references [quantity_break](/tables/quantity_break.md) (`quantity_break_id`)
* `quantity_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `geo_id_to` references [geo](/tables/geo.md) (`geo_id`)
* `weight_break_id` references [quantity_break](/tables/quantity_break.md) (`quantity_break_id`)
* `weight_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `product_store_ship_meth_id` references [product_store_shipment_meth](/tables/product_store_shipment_meth.md) (`product_store_ship_meth_id`)

# Examples

```sql
SELECT * FROM "public"."shipment_cost_estimate" LIMIT 10;
```
