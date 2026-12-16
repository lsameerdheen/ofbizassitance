---
type: PostgreSQL Table
title: public.product_store
description: OFBiz product table with 82 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store
tags: [ofbiz, product, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: true
classified_by: rules
---

# public.product_store

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `primary_store_group_id` | character varying(20) | yes |  | FK |  |
| `store_name` | character varying(100) | yes |  |  |  |
| `company_name` | character varying(100) | yes |  |  |  |
| `title` | character varying(100) | yes |  |  |  |
| `subtitle` | character varying(255) | yes |  |  |  |
| `pay_to_party_id` | character varying(20) | yes |  | FK |  |
| `days_to_cancel_non_pay` | numeric(20,0) | yes |  |  |  |
| `manual_auth_is_capture` | character(1) | yes |  |  |  |
| `prorate_shipping` | character(1) | yes |  |  |  |
| `prorate_taxes` | character(1) | yes |  |  |  |
| `view_cart_on_add` | character(1) | yes |  |  |  |
| `auto_save_cart` | character(1) | yes |  |  |  |
| `auto_approve_reviews` | character(1) | yes |  |  |  |
| `is_demo_store` | character(1) | yes |  |  |  |
| `is_immediately_fulfilled` | character(1) | yes |  |  |  |
| `inventory_facility_id` | character varying(20) | yes |  | FK |  |
| `one_inventory_facility` | character(1) | yes |  |  |  |
| `check_inventory` | character(1) | yes |  |  |  |
| `reserve_inventory` | character(1) | yes |  |  |  |
| `reserve_order_enum_id` | character varying(20) | yes |  | FK |  |
| `require_inventory` | character(1) | yes |  |  |  |
| `balance_res_on_order_creation` | character(1) | yes |  |  |  |
| `requirement_method_enum_id` | character varying(20) | yes |  | FK |  |
| `order_number_prefix` | character varying(60) | yes |  |  |  |
| `default_locale_string` | character varying(10) | yes |  |  |  |
| `default_currency_uom_id` | character varying(20) | yes |  | FK |  |
| `default_time_zone_string` | character varying(60) | yes |  |  |  |
| `default_sales_channel_enum_id` | character varying(20) | yes |  | FK |  |
| `allow_password` | character(1) | yes |  |  |  |
| `default_password` | character varying(255) | yes |  |  |  |
| `explode_order_items` | character(1) | yes |  |  |  |
| `check_gc_balance` | character(1) | yes |  |  |  |
| `retry_failed_auths` | character(1) | yes |  |  |  |
| `header_approved_status` | character varying(20) | yes |  | FK |  |
| `item_approved_status` | character varying(20) | yes |  | FK |  |
| `digital_item_approved_status` | character varying(20) | yes |  | FK |  |
| `header_declined_status` | character varying(20) | yes |  | FK |  |
| `item_declined_status` | character varying(20) | yes |  | FK |  |
| `header_cancel_status` | character varying(20) | yes |  | FK |  |
| `item_cancel_status` | character varying(20) | yes |  | FK |  |
| `auth_declined_message` | character varying(255) | yes |  |  |  |
| `auth_fraud_message` | character varying(255) | yes |  |  |  |
| `auth_error_message` | character varying(255) | yes |  |  |  |
| `visual_theme_id` | character varying(20) | yes |  |  |  |
| `store_credit_account_enum_id` | character varying(20) | yes |  | FK |  |
| `use_primary_email_username` | character(1) | yes |  |  |  |
| `require_customer_role` | character(1) | yes |  |  |  |
| `auto_invoice_digital_items` | character(1) | yes |  |  |  |
| `req_ship_addr_for_dig_items` | character(1) | yes |  |  |  |
| `show_checkout_gift_options` | character(1) | yes |  |  |  |
| `select_payment_type_per_item` | character(1) | yes |  |  |  |
| `show_prices_with_vat_tax` | character(1) | yes |  |  |  |
| `show_tax_is_exempt` | character(1) | yes |  |  |  |
| `vat_tax_auth_geo_id` | character varying(20) | yes |  | FK |  |
| `vat_tax_auth_party_id` | character varying(20) | yes |  | FK |  |
| `enable_auto_suggestion_list` | character(1) | yes |  |  |  |
| `enable_dig_prod_upload` | character(1) | yes |  |  |  |
| `prod_search_exclude_variants` | character(1) | yes |  |  |  |
| `dig_prod_upload_category_id` | character varying(20) | yes |  |  |  |
| `auto_order_cc_try_exp` | character(1) | yes |  |  |  |
| `auto_order_cc_try_other_cards` | character(1) | yes |  |  |  |
| `auto_order_cc_try_later_nsf` | character(1) | yes |  |  |  |
| `auto_order_cc_try_later_max` | numeric(20,0) | yes |  |  |  |
| `store_credit_valid_days` | numeric(20,0) | yes |  |  |  |
| `auto_approve_invoice` | character(1) | yes |  |  |  |
| `auto_approve_order` | character(1) | yes |  |  |  |
| `ship_if_capture_fails` | character(1) | yes |  |  |  |
| `set_owner_upon_issuance` | character(1) | yes |  |  |  |
| `req_return_inventory_receive` | character(1) | yes |  |  |  |
| `add_to_cart_remove_incompat` | character(1) | yes |  |  |  |
| `add_to_cart_replace_upsell` | character(1) | yes |  |  |  |
| `split_pay_pref_per_shp_grp` | character(1) | yes |  |  |  |
| `managed_by_lot` | character(1) | yes |  |  |  |
| `show_out_of_stock_products` | character(1) | yes |  |  |  |
| `order_decimal_quantity` | character(1) | yes |  |  |  |
| `allow_comment` | character(1) | yes |  |  |  |
| `allocate_inventory` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `default_currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `digital_item_approved_status` references [status_item](/tables/status_item.md) (`status_id`)
* `inventory_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `header_approved_status` references [status_item](/tables/status_item.md) (`status_id`)
* `header_cancel_status` references [status_item](/tables/status_item.md) (`status_id`)
* `header_declined_status` references [status_item](/tables/status_item.md) (`status_id`)
* `item_approved_status` references [status_item](/tables/status_item.md) (`status_id`)
* `item_cancel_status` references [status_item](/tables/status_item.md) (`status_id`)
* `item_declined_status` references [status_item](/tables/status_item.md) (`status_id`)
* `pay_to_party_id` references [party](/tables/party.md) (`party_id`)
* `primary_store_group_id` references [product_store_group](/tables/product_store_group.md) (`product_store_group_id`)
* `reserve_order_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `requirement_method_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `default_sales_channel_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `store_credit_account_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `vat_tax_auth_geo_id, vat_tax_auth_party_id` references [tax_authority](/tables/tax_authority.md) (`tax_auth_geo_id, tax_auth_party_id`)

# Referenced by

* [cust_request](/tables/cust_request.md) via `product_store_id`
* [git_hub_user](/tables/git_hub_user.md) via `product_store_id`
* [inventory_item_temp_res](/tables/inventory_item_temp_res.md) via `product_store_id`
* [linked_in_user](/tables/linked_in_user.md) via `product_store_id`
* [o_auth2_git_hub](/tables/o_auth2_git_hub.md) via `product_store_id`
* [o_auth2_linked_in](/tables/o_auth2_linked_in.md) via `product_store_id`
* [order_header](/tables/order_header.md) via `product_store_id`
* [party_profile_default](/tables/party_profile_default.md) via `product_store_id`
* [product_review](/tables/product_review.md) via `product_store_id`
* [product_store_catalog](/tables/product_store_catalog.md) via `product_store_id`
* [product_store_email_setting](/tables/product_store_email_setting.md) via `product_store_id`
* [product_store_facility](/tables/product_store_facility.md) via `product_store_id`
* [product_store_fin_act_setting](/tables/product_store_fin_act_setting.md) via `product_store_id`
* [product_store_group_member](/tables/product_store_group_member.md) via `product_store_id`
* [product_store_keyword_ovrd](/tables/product_store_keyword_ovrd.md) via `product_store_id`
* [product_store_payment_setting](/tables/product_store_payment_setting.md) via `product_store_id`
* [product_store_promo_appl](/tables/product_store_promo_appl.md) via `product_store_id`
* [product_store_role](/tables/product_store_role.md) via `product_store_id`
* [product_store_survey_appl](/tables/product_store_survey_appl.md) via `product_store_id`
* [product_store_telecom_setting](/tables/product_store_telecom_setting.md) via `product_store_id`
* [product_store_vendor_payment](/tables/product_store_vendor_payment.md) via `product_store_id`
* [product_store_vendor_shipment](/tables/product_store_vendor_shipment.md) via `product_store_id`
* [quote](/tables/quote.md) via `product_store_id`
* [segment_group](/tables/segment_group.md) via `product_store_id`
* [shopping_list](/tables/shopping_list.md) via `product_store_id`
* [tax_authority_rate_product](/tables/tax_authority_rate_product.md) via `product_store_id`
* [third_party_login](/tables/third_party_login.md) via `product_store_id`
* [web_site](/tables/web_site.md) via `product_store_id`

# Examples

```sql
SELECT * FROM "public"."product_store" LIMIT 10;
```
