---
type: PostgreSQL Table
title: public.product_store_shipment_meth
description: OFBiz product table with 32 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_shipment_meth
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_store_shipment_meth

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_ship_meth_id` | character varying(20) | no |  | PK |  |
| `product_store_id` | character varying(20) | yes |  |  |  |
| `shipment_method_type_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  |  |  |
| `role_type_id` | character varying(20) | yes |  |  |  |
| `company_party_id` | character varying(20) | yes |  |  |  |
| `min_weight` | numeric(18,6) | yes |  |  |  |
| `max_weight` | numeric(18,6) | yes |  |  |  |
| `min_size` | numeric(18,6) | yes |  |  |  |
| `max_size` | numeric(18,6) | yes |  |  |  |
| `min_total` | numeric(18,2) | yes |  |  |  |
| `max_total` | numeric(18,2) | yes |  |  |  |
| `allow_usps_addr` | character(1) | yes |  |  |  |
| `require_usps_addr` | character(1) | yes |  |  |  |
| `allow_company_addr` | character(1) | yes |  |  |  |
| `require_company_addr` | character(1) | yes |  |  |  |
| `include_no_charge_items` | character(1) | yes |  |  |  |
| `include_feature_group` | character varying(20) | yes |  |  |  |
| `exclude_feature_group` | character varying(20) | yes |  |  |  |
| `include_geo_id` | character varying(20) | yes |  |  |  |
| `exclude_geo_id` | character varying(20) | yes |  |  |  |
| `service_name` | character varying(255) | yes |  |  |  |
| `config_props` | character varying(255) | yes |  |  |  |
| `shipment_custom_method_id` | character varying(20) | yes |  | FK |  |
| `shipment_gateway_config_id` | character varying(20) | yes |  | FK |  |
| `sequence_number` | numeric(20,0) | yes |  |  |  |
| `allowance_percent` | numeric(18,6) | yes |  |  |  |
| `minimum_price` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shipment_custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `shipment_gateway_config_id` references [shipment_gateway_config](/tables/shipment_gateway_config.md) (`shipment_gateway_config_id`)
* `shipment_method_type_id` references [shipment_method_type](/tables/shipment_method_type.md) (`shipment_method_type_id`)

# Referenced by

* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `product_store_ship_meth_id`

# Examples

```sql
SELECT * FROM "public"."product_store_shipment_meth" LIMIT 10;
```
