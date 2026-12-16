---
type: PostgreSQL Table
title: public.shipment_package
description: OFBiz shipment table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_package
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_package

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_package_seq_id` | character varying(20) | no |  | PK |  |
| `shipment_box_type_id` | character varying(20) | yes |  | FK |  |
| `date_created` | timestamp with time zone | yes |  |  |  |
| `box_length` | numeric(18,6) | yes |  |  |  |
| `box_height` | numeric(18,6) | yes |  |  |  |
| `box_width` | numeric(18,6) | yes |  |  |  |
| `dimension_uom_id` | character varying(20) | yes |  | FK |  |
| `weight` | numeric(18,6) | yes |  |  |  |
| `weight_uom_id` | character varying(20) | yes |  | FK |  |
| `insured_value` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shipment_box_type_id` references [shipment_box_type](/tables/shipment_box_type.md) (`shipment_box_type_id`)
* `dimension_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `shipment_id` references [shipment](/tables/shipment.md) (`shipment_id`)
* `weight_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [shipment_package_content](/tables/shipment_package_content.md) via `shipment_id, shipment_package_seq_id`
* [shipment_package_route_seg](/tables/shipment_package_route_seg.md) via `shipment_id, shipment_package_seq_id`
* [shipment_receipt](/tables/shipment_receipt.md) via `shipment_id, shipment_package_seq_id`
* [shipping_document](/tables/shipping_document.md) via `shipment_id, shipment_package_seq_id`

# Examples

```sql
SELECT * FROM "public"."shipment_package" LIMIT 10;
```
