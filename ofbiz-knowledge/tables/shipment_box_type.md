---
type: PostgreSQL Table
title: public.shipment_box_type
description: OFBiz shipment table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_box_type
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_box_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_box_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `dimension_uom_id` | character varying(20) | yes |  | FK |  |
| `box_length` | numeric(18,6) | yes |  |  |  |
| `box_width` | numeric(18,6) | yes |  |  |  |
| `box_height` | numeric(18,6) | yes |  |  |  |
| `weight_uom_id` | character varying(20) | yes |  | FK |  |
| `box_weight` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `dimension_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `weight_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [carrier_shipment_box_type](/tables/carrier_shipment_box_type.md) via `shipment_box_type_id`
* [product](/tables/product.md) via `default_shipment_box_type_id`
* [shipment_package](/tables/shipment_package.md) via `shipment_box_type_id`

# Examples

```sql
SELECT * FROM "public"."shipment_box_type" LIMIT 10;
```
