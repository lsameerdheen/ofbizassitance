---
type: PostgreSQL Table
title: public.shipment_gateway_config
description: OFBiz shipment table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_gateway_config
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_gateway_config

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_gateway_config_id` | character varying(20) | no |  | PK |  |
| `shipment_gateway_conf_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shipment_gateway_conf_type_id` references [shipment_gateway_config_type](/tables/shipment_gateway_config_type.md) (`shipment_gateway_conf_type_id`)

# Referenced by

* [product_store_shipment_meth](/tables/product_store_shipment_meth.md) via `shipment_gateway_config_id`

# Examples

```sql
SELECT * FROM "public"."shipment_gateway_config" LIMIT 10;
```
