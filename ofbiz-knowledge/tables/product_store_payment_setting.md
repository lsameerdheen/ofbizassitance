---
type: PostgreSQL Table
title: public.product_store_payment_setting
description: OFBiz product table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_payment_setting
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_store_payment_setting

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `payment_method_type_id` | character varying(20) | no |  | PK |  |
| `payment_service_type_enum_id` | character varying(20) | no |  | PK |  |
| `payment_service` | character varying(255) | yes |  |  |  |
| `payment_custom_method_id` | character varying(20) | yes |  | FK |  |
| `payment_gateway_config_id` | character varying(20) | yes |  | FK |  |
| `payment_properties_path` | character varying(255) | yes |  |  |  |
| `apply_to_all_products` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `payment_custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `payment_service_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `payment_gateway_config_id` references [payment_gateway_config](/tables/payment_gateway_config.md) (`payment_gateway_config_id`)
* `payment_method_type_id` references [payment_method_type](/tables/payment_method_type.md) (`payment_method_type_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)

# Examples

```sql
SELECT * FROM "public"."product_store_payment_setting" LIMIT 10;
```
