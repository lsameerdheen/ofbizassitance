---
type: PostgreSQL Table
title: public.custom_method
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/custom_method
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 68
---

# public.custom_method

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `custom_method_id` | character varying(20) | no |  | PK |  |
| `custom_method_type_id` | character varying(20) | yes |  | FK |  |
| `custom_method_name` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `custom_method_type_id` references [custom_method_type](/tables/custom_method_type.md) (`custom_method_type_id`)

# Referenced by

* [content](/tables/content.md) via `custom_method_id`
* [cost_component_calc](/tables/cost_component_calc.md) via `cost_custom_method_id`
* [fixed_asset_dep_method](/tables/fixed_asset_dep_method.md) via `depreciation_custom_method_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `invoice_seq_cust_meth_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `order_seq_cust_meth_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `quote_seq_cust_meth_id`
* [product_assoc](/tables/product_assoc.md) via `estimate_calc_method`
* [product_price](/tables/product_price.md) via `custom_price_calc_service`
* [product_promo_action](/tables/product_promo_action.md) via `custom_method_id`
* [product_promo_cond](/tables/product_promo_cond.md) via `custom_method_id`
* [product_store_payment_setting](/tables/product_store_payment_setting.md) via `payment_custom_method_id`
* [product_store_shipment_meth](/tables/product_store_shipment_meth.md) via `shipment_custom_method_id`
* [product_store_telecom_setting](/tables/product_store_telecom_setting.md) via `telecom_custom_method_id`
* [uom_conversion](/tables/uom_conversion.md) via `custom_method_id`
* [uom_conversion_dated](/tables/uom_conversion_dated.md) via `custom_method_id`
* [work_effort](/tables/work_effort.md) via `estimate_calc_method`

# Examples

```sql
SELECT * FROM "public"."custom_method" LIMIT 10;
```
