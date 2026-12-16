---
type: PostgreSQL Table
title: public.product_store_telecom_setting
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_telecom_setting
tags: [ofbiz, product, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: true
classified_by: rules
---

# public.product_store_telecom_setting

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `telecom_method_type_id` | character varying(20) | no |  | PK |  |
| `telecom_msg_type_enum_id` | character varying(20) | no |  | PK |  |
| `telecom_custom_method_id` | character varying(20) | yes |  | FK |  |
| `telecom_gateway_config_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `telecom_custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `telecom_msg_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `telecom_gateway_config_id` references [telecom_gateway_config](/tables/telecom_gateway_config.md) (`telecom_gateway_config_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `telecom_method_type_id` references [telecom_method_type](/tables/telecom_method_type.md) (`telecom_method_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_store_telecom_setting" LIMIT 10;
```
