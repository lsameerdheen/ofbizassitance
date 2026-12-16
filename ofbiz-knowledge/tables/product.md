---
type: PostgreSQL Table
title: public.product
description: OFBiz product table with 74 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 72
---

# public.product

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `product_type_id` | character varying(20) | yes |  | FK |  |
| `primary_product_category_id` | character varying(20) | yes |  | FK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `introduction_date` | timestamp with time zone | yes |  |  |  |
| `release_date` | timestamp with time zone | yes |  |  |  |
| `support_discontinuation_date` | timestamp with time zone | yes |  |  |  |
| `sales_discontinuation_date` | timestamp with time zone | yes |  |  |  |
| `sales_disc_when_not_avail` | character(1) | yes |  |  |  |
| `internal_name` | character varying(255) | yes |  |  |  |
| `brand_name` | character varying(100) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `product_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `long_description` | text | yes |  |  |  |
| `price_detail_text` | character varying(255) | yes |  |  |  |
| `small_image_url` | character varying(2000) | yes |  |  |  |
| `medium_image_url` | character varying(2000) | yes |  |  |  |
| `large_image_url` | character varying(2000) | yes |  |  |  |
| `detail_image_url` | character varying(2000) | yes |  |  |  |
| `original_image_url` | character varying(2000) | yes |  |  |  |
| `detail_screen` | character varying(255) | yes |  |  |  |
| `inventory_message` | character varying(255) | yes |  |  |  |
| `inventory_item_type_id` | character varying(20) | yes |  | FK |  |
| `require_inventory` | character(1) | yes |  |  |  |
| `quantity_uom_id` | character varying(20) | yes |  | FK |  |
| `quantity_included` | numeric(18,6) | yes |  |  |  |
| `pieces_included` | numeric(20,0) | yes |  |  |  |
| `require_amount` | character(1) | yes |  |  |  |
| `fixed_amount` | numeric(18,2) | yes |  |  |  |
| `amount_uom_type_id` | character varying(20) | yes |  | FK |  |
| `weight_uom_id` | character varying(20) | yes |  | FK |  |
| `shipping_weight` | numeric(18,6) | yes |  |  |  |
| `product_weight` | numeric(18,6) | yes |  |  |  |
| `height_uom_id` | character varying(20) | yes |  | FK |  |
| `product_height` | numeric(18,6) | yes |  |  |  |
| `shipping_height` | numeric(18,6) | yes |  |  |  |
| `width_uom_id` | character varying(20) | yes |  | FK |  |
| `product_width` | numeric(18,6) | yes |  |  |  |
| `shipping_width` | numeric(18,6) | yes |  |  |  |
| `depth_uom_id` | character varying(20) | yes |  | FK |  |
| `product_depth` | numeric(18,6) | yes |  |  |  |
| `shipping_depth` | numeric(18,6) | yes |  |  |  |
| `diameter_uom_id` | character varying(20) | yes |  | FK |  |
| `product_diameter` | numeric(18,6) | yes |  |  |  |
| `product_rating` | numeric(18,6) | yes |  |  |  |
| `rating_type_enum` | character varying(20) | yes |  | FK |  |
| `returnable` | character(1) | yes |  |  |  |
| `taxable` | character(1) | yes |  |  |  |
| `charge_shipping` | character(1) | yes |  |  |  |
| `auto_create_keywords` | character(1) | yes |  |  |  |
| `include_in_promotions` | character(1) | yes |  |  |  |
| `is_virtual` | character(1) | yes |  |  |  |
| `is_variant` | character(1) | yes |  |  |  |
| `virtual_variant_method_enum` | character varying(20) | yes |  | FK |  |
| `origin_geo_id` | character varying(20) | yes |  | FK |  |
| `requirement_method_enum_id` | character varying(20) | yes |  | FK |  |
| `bill_of_material_level` | numeric(20,0) | yes |  |  |  |
| `reserv_max_persons` | numeric(18,6) | yes |  |  |  |
| `reserv2nd_p_p_perc` | numeric(18,6) | yes |  |  |  |
| `reserv_nth_p_p_perc` | numeric(18,6) | yes |  |  |  |
| `config_id` | character varying(20) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `in_shipping_box` | character(1) | yes |  |  |  |
| `default_shipment_box_type_id` | character varying(20) | yes |  | FK |  |
| `lot_id_filled_in` | character varying(255) | yes |  |  |  |
| `order_decimal_quantity` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `amount_uom_type_id` references [uom_type](/tables/uom_type.md) (`uom_type_id`)
* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `depth_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `diameter_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `height_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `inventory_item_type_id` references [inventory_item_type](/tables/inventory_item_type.md) (`inventory_item_type_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `origin_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `primary_product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `quantity_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `rating_type_enum` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `requirement_method_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `default_shipment_box_type_id` references [shipment_box_type](/tables/shipment_box_type.md) (`shipment_box_type_id`)
* `product_type_id` references [product_type](/tables/product_type.md) (`product_type_id`)
* `virtual_variant_method_enum` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `weight_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `width_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [agreement](/tables/agreement.md) via `product_id`
* [agreement_product_appl](/tables/agreement_product_appl.md) via `product_id`
* [cart_abandoned_line](/tables/cart_abandoned_line.md) via `product_id`
* [communication_event_product](/tables/communication_event_product.md) via `product_id`
* [cost_component](/tables/cost_component.md) via `product_id`
* [cust_request_item](/tables/cust_request_item.md) via `product_id`
* [fixed_asset](/tables/fixed_asset.md) via `instance_of_product_id`
* [fixed_asset_product](/tables/fixed_asset_product.md) via `product_id`
* [good_identification](/tables/good_identification.md) via `product_id`
* [inventory_item](/tables/inventory_item.md) via `product_id`
* [inventory_item_temp_res](/tables/inventory_item_temp_res.md) via `product_id`
* [invoice_item](/tables/invoice_item.md) via `product_id`
* [mrp_event](/tables/mrp_event.md) via `product_id`
* [order_item](/tables/order_item.md) via `product_id`
* [order_summary_entry](/tables/order_summary_entry.md) via `product_id`
* [party_need](/tables/party_need.md) via `product_id`
* [product_assoc](/tables/product_assoc.md) via `product_id_to`
* [product_assoc](/tables/product_assoc.md) via `product_id`
* [product_attribute](/tables/product_attribute.md) via `product_id`
* [product_average_cost](/tables/product_average_cost.md) via `product_id`
* [product_calculated_info](/tables/product_calculated_info.md) via `product_id`
* [product_category_member](/tables/product_category_member.md) via `product_id`
* [product_config](/tables/product_config.md) via `product_id`
* [product_config_product](/tables/product_config_product.md) via `product_id`
* [product_config_stats](/tables/product_config_stats.md) via `product_id`
* [product_content](/tables/product_content.md) via `product_id`
* [product_cost_component_calc](/tables/product_cost_component_calc.md) via `product_id`
* [product_facility](/tables/product_facility.md) via `product_id`
* [product_facility_assoc](/tables/product_facility_assoc.md) via `product_id`
* [product_facility_location](/tables/product_facility_location.md) via `product_id`
* [product_feature_appl](/tables/product_feature_appl.md) via `product_id`
* [product_feature_appl_attr](/tables/product_feature_appl_attr.md) via `product_id`
* [product_geo](/tables/product_geo.md) via `product_id`
* [product_gl_account](/tables/product_gl_account.md) via `product_id`
* [product_group_order](/tables/product_group_order.md) via `product_id`
* [product_keyword_new](/tables/product_keyword_new.md) via `product_id`
* [product_maint](/tables/product_maint.md) via `product_id`
* [product_manufacturing_rule](/tables/product_manufacturing_rule.md) via `product_id_for`
* [product_manufacturing_rule](/tables/product_manufacturing_rule.md) via `product_id_in`
* [product_manufacturing_rule](/tables/product_manufacturing_rule.md) via `product_id`
* [product_manufacturing_rule](/tables/product_manufacturing_rule.md) via `product_id_in_subst`
* [product_meter](/tables/product_meter.md) via `product_id`
* [product_order_item](/tables/product_order_item.md) via `product_id`
* [product_payment_method_type](/tables/product_payment_method_type.md) via `product_id`
* [product_price](/tables/product_price.md) via `product_id`
* [product_promo_product](/tables/product_promo_product.md) via `product_id`
* [product_review](/tables/product_review.md) via `product_id`
* [product_role](/tables/product_role.md) via `product_id`
* [product_subscription_resource](/tables/product_subscription_resource.md) via `product_id`
* [quote_item](/tables/quote_item.md) via `product_id`
* [reorder_guideline](/tables/reorder_guideline.md) via `product_id`
* [requirement](/tables/requirement.md) via `product_id`
* [return_item](/tables/return_item.md) via `product_id`
* [sales_forecast_detail](/tables/sales_forecast_detail.md) via `product_id`
* [shipment_item](/tables/shipment_item.md) via `product_id`
* [shipment_package_content](/tables/shipment_package_content.md) via `sub_product_id`
* [shipment_receipt](/tables/shipment_receipt.md) via `product_id`
* [shopping_list_item](/tables/shopping_list_item.md) via `product_id`
* [subscription](/tables/subscription.md) via `product_id`
* [supplier_product](/tables/supplier_product.md) via `product_id`
* [vendor_product](/tables/vendor_product.md) via `product_id`
* [work_effort_good_standard](/tables/work_effort_good_standard.md) via `product_id`
* [work_effort_inv_res](/tables/work_effort_inv_res.md) via `wegs_product_id`

# Examples

```sql
SELECT * FROM "public"."product" LIMIT 10;
```
