---
type: PostgreSQL Table
title: public.shipment_package_route_seg
description: OFBiz shipment table with 20 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_package_route_seg
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_package_route_seg

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_package_seq_id` | character varying(20) | no |  | PK |  |
| `shipment_route_segment_id` | character varying(20) | no |  | PK |  |
| `tracking_code` | character varying(60) | yes |  |  |  |
| `box_number` | character varying(60) | yes |  |  |  |
| `label_image` | bytea | yes |  |  |  |
| `label_intl_sign_image` | bytea | yes |  |  |  |
| `label_html` | text | yes |  |  |  |
| `label_printed` | character(1) | yes |  |  |  |
| `international_invoice` | bytea | yes |  |  |  |
| `package_transport_cost` | numeric(18,2) | yes |  |  |  |
| `package_service_cost` | numeric(18,2) | yes |  |  |  |
| `package_other_cost` | numeric(18,2) | yes |  |  |  |
| `cod_amount` | numeric(18,2) | yes |  |  |  |
| `insured_amount` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `shipment_id, shipment_route_segment_id` references [shipment_route_segment](/tables/shipment_route_segment.md) (`shipment_id, shipment_route_segment_id`)
* `shipment_id, shipment_package_seq_id` references [shipment_package](/tables/shipment_package.md) (`shipment_id, shipment_package_seq_id`)

# Examples

```sql
SELECT * FROM "public"."shipment_package_route_seg" LIMIT 10;
```
