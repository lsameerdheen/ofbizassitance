---
type: PostgreSQL Table
title: public.enumeration
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/enumeration
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 344
---

# public.enumeration

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `enum_id` | character varying(20) | no |  | PK |  |
| `enum_type_id` | character varying(20) | yes |  | FK |  |
| `enum_code` | character varying(60) | yes |  |  |  |
| `sequence_id` | character varying(20) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `enum_type_id` references [enumeration_type](/tables/enumeration_type.md) (`enum_type_id`)

# Referenced by

* [allocation_plan_item](/tables/allocation_plan_item.md) via `plan_method_enum_id`
* [communication_event](/tables/communication_event.md) via `reason_enum_id`
* [content](/tables/content.md) via `privilege_enum_id`
* [content_purpose_operation](/tables/content_purpose_operation.md) via `privilege_enum_id`
* [cust_request](/tables/cust_request.md) via `sales_channel_enum_id`
* [email_template_setting](/tables/email_template_setting.md) via `email_type`
* [example_feature](/tables/example_feature.md) via `feature_source_enum_id`
* [excel_import_history](/tables/excel_import_history.md) via `thru_reason_id`
* [excel_import_history](/tables/excel_import_history.md) via `status_id`
* [facility_location](/tables/facility_location.md) via `location_type_enum_id`
* [fin_account_trans](/tables/fin_account_trans.md) via `reason_enum_id`
* [fin_account_type](/tables/fin_account_type.md) via `replenish_enum_id`
* [fixed_asset](/tables/fixed_asset.md) via `class_enum_id`
* [geo_point](/tables/geo_point.md) via `geo_point_type_enum_id`
* [gift_card_fulfillment](/tables/gift_card_fulfillment.md) via `type_enum_id`
* [inventory_item_detail](/tables/inventory_item_detail.md) via `reason_enum_id`
* [job_interview](/tables/job_interview.md) via `grade_secured_enum_id`
* [job_manager_lock](/tables/job_manager_lock.md) via `reason_enum_id`
* [job_requisition](/tables/job_requisition.md) via `exam_type_enum_id`
* [job_requisition](/tables/job_requisition.md) via `job_posting_type_enum_id`
* [keyword_thesaurus](/tables/keyword_thesaurus.md) via `relationship_enum_id`
* [order_header](/tables/order_header.md) via `sales_channel_enum_id`
* [order_item_change](/tables/order_item_change.md) via `reason_enum_id`
* [order_item_change](/tables/order_item_change.md) via `change_type_enum_id`
* [order_notification](/tables/order_notification.md) via `email_type`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `cogs_method_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `tax_form_id`
* [payment_gateway_response](/tables/payment_gateway_response.md) via `payment_service_type_enum_id`
* [payment_gateway_response](/tables/payment_gateway_response.md) via `trans_code_enum_id`
* [person](/tables/person.md) via `employment_status_enum_id`
* [person](/tables/person.md) via `residence_status_enum_id`
* [product](/tables/product.md) via `rating_type_enum`
* [product](/tables/product.md) via `requirement_method_enum_id`
* [product](/tables/product.md) via `virtual_variant_method_enum`
* [product_category_link](/tables/product_category_link.md) via `link_type_enum_id`
* [product_facility](/tables/product_facility.md) via `replenish_method_enum_id`
* [product_facility](/tables/product_facility.md) via `requirement_method_enum_id`
* [product_geo](/tables/product_geo.md) via `product_geo_enum_id`
* [product_keyword_new](/tables/product_keyword_new.md) via `keyword_type_id`
* [product_price_cond](/tables/product_price_cond.md) via `input_param_enum_id`
* [product_price_cond](/tables/product_price_cond.md) via `operator_enum_id`
* [product_promo_action](/tables/product_promo_action.md) via `product_promo_action_enum_id`
* [product_promo_category](/tables/product_promo_category.md) via `product_promo_appl_enum_id`
* [product_promo_cond](/tables/product_promo_cond.md) via `input_param_enum_id`
* [product_promo_cond](/tables/product_promo_cond.md) via `operator_enum_id`
* [product_promo_product](/tables/product_promo_product.md) via `product_promo_appl_enum_id`
* [product_store](/tables/product_store.md) via `reserve_order_enum_id`
* [product_store](/tables/product_store.md) via `requirement_method_enum_id`
* [product_store](/tables/product_store.md) via `default_sales_channel_enum_id`
* [product_store](/tables/product_store.md) via `store_credit_account_enum_id`
* [product_store_email_setting](/tables/product_store_email_setting.md) via `email_type`
* [product_store_fin_act_setting](/tables/product_store_fin_act_setting.md) via `replenish_method_enum_id`
* [product_store_keyword_ovrd](/tables/product_store_keyword_ovrd.md) via `target_type_enum_id`
* [product_store_payment_setting](/tables/product_store_payment_setting.md) via `payment_service_type_enum_id`
* [product_store_telecom_setting](/tables/product_store_telecom_setting.md) via `telecom_msg_type_enum_id`
* [product_store_vendor_payment](/tables/product_store_vendor_payment.md) via `credit_card_enum_id`
* [quote](/tables/quote.md) via `sales_channel_enum_id`
* [sales_opportunity](/tables/sales_opportunity.md) via `type_enum_id`
* [tracking_code_visit](/tables/tracking_code_visit.md) via `source_enum_id`
* [uom_conversion_dated](/tables/uom_conversion_dated.md) via `purpose_enum_id`
* [visual_theme_resource](/tables/visual_theme_resource.md) via `resource_type_enum_id`
* [work_effort](/tables/work_effort.md) via `scope_enum_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `delegate_reason_enum_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `expectation_enum_id`

# Examples

```sql
SELECT * FROM "public"."enumeration" LIMIT 10;
```
