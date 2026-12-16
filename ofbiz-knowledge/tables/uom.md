---
type: PostgreSQL Table
title: public.uom
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/uom
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 269
---

# public.uom

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `uom_id` | character varying(20) | no |  | PK |  |
| `uom_type_id` | character varying(20) | yes |  | FK |  |
| `abbreviation` | character varying(60) | yes |  |  |  |
| `numeric_code` | numeric(20,0) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `uom_type_id` references [uom_type](/tables/uom_type.md) (`uom_type_id`)

# Referenced by

* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `currency_uom_id`
* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `orig_currency_uom_id`
* [billing_account](/tables/billing_account.md) via `account_currency_uom_id`
* [billing_account_term](/tables/billing_account_term.md) via `uom_id`
* [cost_component](/tables/cost_component.md) via `cost_uom_id`
* [cost_component_calc](/tables/cost_component_calc.md) via `currency_uom_id`
* [cust_request](/tables/cust_request.md) via `maximum_amount_uom_id`
* [cust_request](/tables/cust_request.md) via `currency_uom_id`
* [example_item](/tables/example_item.md) via `amount_uom_id`
* [facility](/tables/facility.md) via `default_dimension_uom_id`
* [facility](/tables/facility.md) via `default_weight_uom_id`
* [facility](/tables/facility.md) via `facility_size_uom_id`
* [fin_account](/tables/fin_account.md) via `currency_uom_id`
* [fixed_asset](/tables/fixed_asset.md) via `uom_id`
* [fixed_asset_maint](/tables/fixed_asset_maint.md) via `interval_uom_id`
* [fixed_asset_product](/tables/fixed_asset_product.md) via `quantity_uom_id`
* [fixed_asset_std_cost](/tables/fixed_asset_std_cost.md) via `amount_uom_id`
* [geo_point](/tables/geo_point.md) via `elevation_uom_id`
* [inventory_item](/tables/inventory_item.md) via `currency_uom_id`
* [inventory_item](/tables/inventory_item.md) via `uom_id`
* [invoice](/tables/invoice.md) via `currency_uom_id`
* [invoice_item](/tables/invoice_item.md) via `uom_id`
* [marketing_campaign](/tables/marketing_campaign.md) via `currency_uom_id`
* [order_delivery_schedule](/tables/order_delivery_schedule.md) via `total_cubic_uom_id`
* [order_delivery_schedule](/tables/order_delivery_schedule.md) via `total_weight_uom_id`
* [order_header](/tables/order_header.md) via `currency_uom`
* [order_item](/tables/order_item.md) via `recurring_freq_uom_id`
* [order_term](/tables/order_term.md) via `uom_id`
* [party](/tables/party.md) via `preferred_currency_uom_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `base_currency_uom_id`
* [payment](/tables/payment.md) via `actual_currency_uom_id`
* [payment](/tables/payment.md) via `currency_uom_id`
* [payment_gateway_response](/tables/payment_gateway_response.md) via `currency_uom_id`
* [period_type](/tables/period_type.md) via `uom_id`
* [product](/tables/product.md) via `depth_uom_id`
* [product](/tables/product.md) via `diameter_uom_id`
* [product](/tables/product.md) via `height_uom_id`
* [product](/tables/product.md) via `quantity_uom_id`
* [product](/tables/product.md) via `weight_uom_id`
* [product](/tables/product.md) via `width_uom_id`
* [product_content](/tables/product_content.md) via `use_time_uom_id`
* [product_feature](/tables/product_feature.md) via `uom_id`
* [product_feature_price](/tables/product_feature_price.md) via `currency_uom_id`
* [product_maint](/tables/product_maint.md) via `interval_uom_id`
* [product_meter](/tables/product_meter.md) via `meter_uom_id`
* [product_meter_type](/tables/product_meter_type.md) via `default_uom_id`
* [product_price](/tables/product_price.md) via `currency_uom_id`
* [product_price](/tables/product_price.md) via `term_uom_id`
* [product_store](/tables/product_store.md) via `default_currency_uom_id`
* [product_subscription_resource](/tables/product_subscription_resource.md) via `available_time_uom_id`
* [product_subscription_resource](/tables/product_subscription_resource.md) via `cancl_autm_ext_time_uom_id`
* [product_subscription_resource](/tables/product_subscription_resource.md) via `grace_period_on_expiry_uom_id`
* [product_subscription_resource](/tables/product_subscription_resource.md) via `max_life_time_uom_id`
* [product_subscription_resource](/tables/product_subscription_resource.md) via `use_time_uom_id`
* [quote](/tables/quote.md) via `currency_uom_id`
* [quote_item](/tables/quote_item.md) via `uom_id`
* [rate_amount](/tables/rate_amount.md) via `rate_currency_uom_id`
* [return_header](/tables/return_header.md) via `currency_uom_id`
* [sales_forecast](/tables/sales_forecast.md) via `currency_uom_id`
* [sales_forecast_detail](/tables/sales_forecast_detail.md) via `quantity_uom_id`
* [sales_forecast_history](/tables/sales_forecast_history.md) via `currency_uom_id`
* [sales_opportunity](/tables/sales_opportunity.md) via `currency_uom_id`
* [sales_opportunity_history](/tables/sales_opportunity_history.md) via `currency_uom_id`
* [shipment](/tables/shipment.md) via `currency_uom_id`
* [shipment_box_type](/tables/shipment_box_type.md) via `dimension_uom_id`
* [shipment_box_type](/tables/shipment_box_type.md) via `weight_uom_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `price_uom_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `quantity_uom_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `weight_uom_id`
* [shipment_package](/tables/shipment_package.md) via `dimension_uom_id`
* [shipment_package](/tables/shipment_package.md) via `weight_uom_id`
* [shipment_package_route_seg](/tables/shipment_package_route_seg.md) via `currency_uom_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `billing_weight_uom_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `currency_uom_id`
* [shipment_time_estimate](/tables/shipment_time_estimate.md) via `lead_time_uom_id`
* [subscription](/tables/subscription.md) via `available_time_uom_id`
* [subscription](/tables/subscription.md) via `cancl_autm_ext_time_uom_id`
* [subscription](/tables/subscription.md) via `grace_period_on_expiry_uom_id`
* [subscription](/tables/subscription.md) via `max_life_time_uom_id`
* [subscription](/tables/subscription.md) via `use_time_uom_id`
* [supplier_product](/tables/supplier_product.md) via `currency_uom_id`
* [supplier_product](/tables/supplier_product.md) via `quantity_uom_id`
* [supplier_product_feature](/tables/supplier_product_feature.md) via `uom_id`
* [uom_conversion](/tables/uom_conversion.md) via `uom_id`
* [uom_conversion](/tables/uom_conversion.md) via `uom_id_to`
* [uom_conversion_dated](/tables/uom_conversion_dated.md) via `uom_id`
* [uom_conversion_dated](/tables/uom_conversion_dated.md) via `uom_id_to`
* [uom_group](/tables/uom_group.md) via `uom_id`
* [work_effort](/tables/work_effort.md) via `money_uom_id`

# Examples

```sql
SELECT * FROM "public"."uom" LIMIT 10;
```
