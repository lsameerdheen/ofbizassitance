---
type: PostgreSQL Table
title: public.user_login
description: OFBiz security table with 21 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/user_login
tags: [ofbiz, security, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: security
contains_pii: true
classified_by: rules
row_estimate: 36
---

# public.user_login

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `user_login_id` | character varying(255) | no |  | PK |  |
| `user_full_name` | character varying(100) | yes |  |  |  |
| `current_password` | character varying(255) | yes |  |  |  |
| `password_hint` | character varying(255) | yes |  |  |  |
| `is_system` | character(1) | yes |  |  |  |
| `enabled` | character(1) | yes |  |  |  |
| `has_logged_out` | character(1) | yes |  |  |  |
| `require_password_change` | character(1) | yes |  |  |  |
| `last_currency_uom` | character varying(20) | yes |  |  |  |
| `last_locale` | character varying(10) | yes |  |  |  |
| `last_time_zone` | character varying(60) | yes |  |  |  |
| `disabled_date_time` | timestamp with time zone | yes |  |  |  |
| `successive_failed_logins` | numeric(20,0) | yes |  |  |  |
| `external_auth_id` | character varying(255) | yes |  |  |  |
| `user_ldap_dn` | character varying(255) | yes |  |  |  |
| `disabled_by` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [agreement_status](/tables/agreement_status.md) via `change_by_user_login_id`
* [allocation_plan_header](/tables/allocation_plan_header.md) via `created_by_user_login`
* [allocation_plan_header](/tables/allocation_plan_header.md) via `last_modified_by_user_login`
* [allocation_plan_item](/tables/allocation_plan_item.md) via `created_by_user_login`
* [allocation_plan_item](/tables/allocation_plan_item.md) via `last_modified_by_user_login`
* [budget_status](/tables/budget_status.md) via `change_by_user_login_id`
* [contact_list](/tables/contact_list.md) via `created_by_user_login`
* [contact_list](/tables/contact_list.md) via `last_modified_by_user_login`
* [contact_list_comm_status](/tables/contact_list_comm_status.md) via `change_by_user_login_id`
* [content](/tables/content.md) via `created_by_user_login`
* [content](/tables/content.md) via `last_modified_by_user_login`
* [content_assoc](/tables/content_assoc.md) via `created_by_user_login`
* [content_assoc](/tables/content_assoc.md) via `last_modified_by_user_login`
* [cust_request_status](/tables/cust_request_status.md) via `change_by_user_login_id`
* [data_resource](/tables/data_resource.md) via `created_by_user_login`
* [data_resource](/tables/data_resource.md) via `last_modified_by_user_login`
* [example_status](/tables/example_status.md) via `change_by_user_login_id`
* [excel_import_history](/tables/excel_import_history.md) via `user_login_id`
* [fin_account_status](/tables/fin_account_status.md) via `change_by_user_login_id`
* [inventory_item_status](/tables/inventory_item_status.md) via `change_by_user_login_id`
* [invoice_status](/tables/invoice_status.md) via `change_by_user_login_id`
* [item_issuance](/tables/item_issuance.md) via `issued_by_user_login_id`
* [job_sandbox](/tables/job_sandbox.md) via `auth_user_login_id`
* [job_sandbox](/tables/job_sandbox.md) via `run_as_user`
* [mrp_run_log](/tables/mrp_run_log.md) via `run_by_user_login_id`
* [order_adjustment](/tables/order_adjustment.md) via `created_by_user_login`
* [order_header](/tables/order_header.md) via `created_by`
* [order_item](/tables/order_item.md) via `dont_cancel_set_user_login`
* [order_item](/tables/order_item.md) via `change_by_user_login_id`
* [order_item_change](/tables/order_item_change.md) via `change_user_login`
* [order_payment_preference](/tables/order_payment_preference.md) via `created_by_user_login`
* [order_status](/tables/order_status.md) via `status_user_login`
* [party](/tables/party.md) via `created_by_user_login`
* [party](/tables/party.md) via `last_modified_by_user_login`
* [party_status](/tables/party_status.md) via `change_by_user_login_id`
* [picklist_role](/tables/picklist_role.md) via `created_by_user_login`
* [picklist_role](/tables/picklist_role.md) via `last_modified_by_user_login`
* [picklist_status](/tables/picklist_status.md) via `change_by_user_login_id`
* [picklist_status_history](/tables/picklist_status_history.md) via `change_user_login_id`
* [product](/tables/product.md) via `created_by_user_login`
* [product](/tables/product.md) via `last_modified_by_user_login`
* [product_feature_price](/tables/product_feature_price.md) via `created_by_user_login`
* [product_feature_price](/tables/product_feature_price.md) via `last_modified_by_user_login`
* [product_price](/tables/product_price.md) via `created_by_user_login`
* [product_price](/tables/product_price.md) via `last_modified_by_user_login`
* [product_price_change](/tables/product_price_change.md) via `changed_by_user_login`
* [product_promo](/tables/product_promo.md) via `created_by_user_login`
* [product_promo](/tables/product_promo.md) via `last_modified_by_user_login`
* [product_promo_code](/tables/product_promo_code.md) via `created_by_user_login`
* [product_promo_code](/tables/product_promo_code.md) via `last_modified_by_user_login`
* [product_review](/tables/product_review.md) via `user_login_id`
* [quote_adjustment](/tables/quote_adjustment.md) via `created_by_user_login`
* [requirement_status](/tables/requirement_status.md) via `change_by_user_login_id`
* [return_adjustment](/tables/return_adjustment.md) via `created_by_user_login`
* [return_status](/tables/return_status.md) via `change_by_user_login_id`
* [sales_forecast](/tables/sales_forecast.md) via `created_by_user_login_id`
* [sales_forecast](/tables/sales_forecast.md) via `modified_by_user_login_id`
* [sales_forecast_history](/tables/sales_forecast_history.md) via `modified_by_user_login_id`
* [sales_opportunity](/tables/sales_opportunity.md) via `created_by_user_login`
* [sales_opportunity_history](/tables/sales_opportunity_history.md) via `modified_by_user_login`
* [shipment_receipt](/tables/shipment_receipt.md) via `received_by_user_login_id`
* [shipment_status](/tables/shipment_status.md) via `change_by_user_login_id`
* [testing_status](/tables/testing_status.md) via `change_by_user_login_id`
* [timesheet](/tables/timesheet.md) via `approved_by_user_login_id`
* [user_login_history](/tables/user_login_history.md) via `user_login_id`
* [user_login_password_history](/tables/user_login_password_history.md) via `user_login_id`
* [user_login_security_group](/tables/user_login_security_group.md) via `user_login_id`
* [user_login_session](/tables/user_login_session.md) via `user_login_id`
* [web_user_preference](/tables/web_user_preference.md) via `user_login_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `assigned_by_user_login_id`
* [work_effort_review](/tables/work_effort_review.md) via `user_login_id`
* [work_effort_status](/tables/work_effort_status.md) via `set_by_user_login`

# Examples

```sql
SELECT * FROM "public"."user_login" LIMIT 10;
```
