---
type: PostgreSQL Table
title: public.party
description: OFBiz party table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
row_estimate: 120
---

# public.party

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `party_type_id` | character varying(20) | yes |  | FK |  |
| `external_id` | character varying(20) | yes |  |  |  |
| `preferred_currency_uom_id` | character varying(20) | yes |  | FK |  |
| `description` | text | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `data_source_id` | character varying(20) | yes |  | FK |  |
| `is_unread` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `preferred_currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `party_type_id` references [party_type](/tables/party_type.md) (`party_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `party_id`
* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `party_id`
* [affiliate](/tables/affiliate.md) via `party_id`
* [agreement_party_applic](/tables/agreement_party_applic.md) via `party_id`
* [agreement_role](/tables/agreement_role.md) via `party_id`
* [billing_account_role](/tables/billing_account_role.md) via `party_id`
* [budget_review](/tables/budget_review.md) via `party_id`
* [budget_role](/tables/budget_role.md) via `party_id`
* [carrier_shipment_box_type](/tables/carrier_shipment_box_type.md) via `party_id`
* [carrier_shipment_method](/tables/carrier_shipment_method.md) via `party_id`
* [communication_event](/tables/communication_event.md) via `party_id_from`
* [communication_event](/tables/communication_event.md) via `party_id_to`
* [communication_event_role](/tables/communication_event_role.md) via `party_id`
* [contact_list](/tables/contact_list.md) via `owner_party_id`
* [contact_list_comm_status](/tables/contact_list_comm_status.md) via `party_id`
* [contact_list_party](/tables/contact_list_party.md) via `party_id`
* [content_approval](/tables/content_approval.md) via `party_id`
* [content_revision](/tables/content_revision.md) via `committed_by_party_id`
* [cost_component](/tables/cost_component.md) via `party_id`
* [cust_request](/tables/cust_request.md) via `from_party_id`
* [cust_request_party](/tables/cust_request_party.md) via `party_id`
* [cust_request_type](/tables/cust_request_type.md) via `party_id`
* [custom_time_period](/tables/custom_time_period.md) via `organization_party_id`
* [empl_leave](/tables/empl_leave.md) via `approver_party_id`
* [empl_leave](/tables/empl_leave.md) via `party_id`
* [empl_position](/tables/empl_position.md) via `party_id`
* [empl_position_fulfillment](/tables/empl_position_fulfillment.md) via `party_id`
* [employment](/tables/employment.md) via `party_id_from`
* [employment](/tables/employment.md) via `party_id_to`
* [employment_app](/tables/employment_app.md) via `approver_party_id`
* [facility](/tables/facility.md) via `owner_party_id`
* [facility_carrier_shipment](/tables/facility_carrier_shipment.md) via `party_id`
* [facility_party](/tables/facility_party.md) via `party_id`
* [fin_account](/tables/fin_account.md) via `organization_party_id`
* [fin_account](/tables/fin_account.md) via `owner_party_id`
* [fin_account_trans](/tables/fin_account_trans.md) via `party_id`
* [fin_account_trans](/tables/fin_account_trans.md) via `performed_by_party_id`
* [fin_account_type_gl_account](/tables/fin_account_type_gl_account.md) via `organization_party_id`
* [fixed_asset](/tables/fixed_asset.md) via `party_id`
* [fixed_asset_registration](/tables/fixed_asset_registration.md) via `gov_agency_party_id`
* [fixed_asset_type_gl_account](/tables/fixed_asset_type_gl_account.md) via `organization_party_id`
* [gift_card_fulfillment](/tables/gift_card_fulfillment.md) via `party_id`
* [gl_account_history](/tables/gl_account_history.md) via `organization_party_id`
* [gl_account_organization](/tables/gl_account_organization.md) via `organization_party_id`
* [gl_account_type_default](/tables/gl_account_type_default.md) via `organization_party_id`
* [gl_journal](/tables/gl_journal.md) via `organization_party_id`
* [gl_reconciliation](/tables/gl_reconciliation.md) via `organization_party_id`
* [inventory_item](/tables/inventory_item.md) via `owner_party_id`
* [inventory_item](/tables/inventory_item.md) via `party_id`
* [invoice](/tables/invoice.md) via `party_id`
* [invoice](/tables/invoice.md) via `party_id_from`
* [invoice_item](/tables/invoice_item.md) via `override_org_party_id`
* [invoice_item](/tables/invoice_item.md) via `tax_auth_party_id`
* [invoice_item_type_gl_account](/tables/invoice_item_type_gl_account.md) via `organization_party_id`
* [invoice_role](/tables/invoice_role.md) via `party_id`
* [item_issuance_role](/tables/item_issuance_role.md) via `party_id`
* [job_interview](/tables/job_interview.md) via `job_interviewee_party_id`
* [job_interview](/tables/job_interview.md) via `job_interviewer_party_id`
* [marital_status](/tables/marital_status.md) via `party_id`
* [note_data](/tables/note_data.md) via `note_party`
* [order_item_role](/tables/order_item_role.md) via `party_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `carrier_party_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `supplier_party_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `vendor_party_id`
* [order_role](/tables/order_role.md) via `party_id`
* [party_acctg_preference](/tables/party_acctg_preference.md) via `party_id`
* [party_attribute](/tables/party_attribute.md) via `party_id`
* [party_benefit](/tables/party_benefit.md) via `party_id_from`
* [party_benefit](/tables/party_benefit.md) via `party_id_to`
* [party_carrier_account](/tables/party_carrier_account.md) via `carrier_party_id`
* [party_carrier_account](/tables/party_carrier_account.md) via `party_id`
* [party_classification](/tables/party_classification.md) via `party_id`
* [party_contact_mech](/tables/party_contact_mech.md) via `party_id`
* [party_contact_mech_purpose](/tables/party_contact_mech_purpose.md) via `party_id`
* [party_content](/tables/party_content.md) via `party_id`
* [party_data_source](/tables/party_data_source.md) via `party_id`
* [party_geo_point](/tables/party_geo_point.md) via `party_id`
* [party_gl_account](/tables/party_gl_account.md) via `organization_party_id`
* [party_gl_account](/tables/party_gl_account.md) via `party_id`
* [party_group](/tables/party_group.md) via `party_id`
* [party_ics_avs_override](/tables/party_ics_avs_override.md) via `party_id`
* [party_identification](/tables/party_identification.md) via `party_id`
* [party_invitation](/tables/party_invitation.md) via `party_id_from`
* [party_invitation_group_assoc](/tables/party_invitation_group_assoc.md) via `party_id_to`
* [party_name_history](/tables/party_name_history.md) via `party_id`
* [party_need](/tables/party_need.md) via `party_id`
* [party_note](/tables/party_note.md) via `party_id`
* [party_pref_doc_type_tpl](/tables/party_pref_doc_type_tpl.md) via `party_id`
* [party_profile_default](/tables/party_profile_default.md) via `party_id`
* [party_qual](/tables/party_qual.md) via `party_id`
* [party_rate_new](/tables/party_rate_new.md) via `party_id`
* [party_resume](/tables/party_resume.md) via `party_id`
* [party_role](/tables/party_role.md) via `party_id`
* [party_skill](/tables/party_skill.md) via `party_id`
* [party_status](/tables/party_status.md) via `party_id`
* [party_tax_auth_info](/tables/party_tax_auth_info.md) via `party_id`
* [payment](/tables/payment.md) via `party_id_from`
* [payment](/tables/payment.md) via `party_id_to`
* [payment_gl_account_type_map](/tables/payment_gl_account_type_map.md) via `organization_party_id`
* [payment_method](/tables/payment_method.md) via `party_id`
* [payment_method_type_gl_account](/tables/payment_method_type_gl_account.md) via `organization_party_id`
* [payroll_preference](/tables/payroll_preference.md) via `party_id`
* [perf_review](/tables/perf_review.md) via `employee_party_id`
* [perf_review](/tables/perf_review.md) via `manager_party_id`
* [perf_review_item](/tables/perf_review_item.md) via `employee_party_id`
* [performance_note](/tables/performance_note.md) via `party_id`
* [person](/tables/person.md) via `party_id`
* [person_training](/tables/person_training.md) via `party_id`
* [product_average_cost](/tables/product_average_cost.md) via `organization_party_id`
* [product_category_gl_account](/tables/product_category_gl_account.md) via `organization_party_id`
* [product_gl_account](/tables/product_gl_account.md) via `organization_party_id`
* [product_price](/tables/product_price.md) via `tax_auth_party_id`
* [product_promo](/tables/product_promo.md) via `override_org_party_id`
* [product_promo_code_party](/tables/product_promo_code_party.md) via `party_id`
* [product_promo_use](/tables/product_promo_use.md) via `party_id`
* [product_store](/tables/product_store.md) via `pay_to_party_id`
* [product_store_vendor_payment](/tables/product_store_vendor_payment.md) via `vendor_party_id`
* [product_store_vendor_shipment](/tables/product_store_vendor_shipment.md) via `carrier_party_id`
* [product_store_vendor_shipment](/tables/product_store_vendor_shipment.md) via `vendor_party_id`
* [quote](/tables/quote.md) via `party_id`
* [quote_role](/tables/quote_role.md) via `party_id`
* [rate_amount](/tables/rate_amount.md) via `party_id`
* [reorder_guideline](/tables/reorder_guideline.md) via `party_id`
* [requirement_role](/tables/requirement_role.md) via `party_id`
* [responding_party](/tables/responding_party.md) via `party_id`
* [return_header](/tables/return_header.md) via `from_party_id`
* [return_header](/tables/return_header.md) via `to_party_id`
* [sales_forecast](/tables/sales_forecast.md) via `internal_party_id`
* [sales_forecast](/tables/sales_forecast.md) via `organization_party_id`
* [sales_forecast_history](/tables/sales_forecast_history.md) via `internal_party_id`
* [sales_forecast_history](/tables/sales_forecast_history.md) via `organization_party_id`
* [sales_opportunity_role](/tables/sales_opportunity_role.md) via `party_id`
* [shipment](/tables/shipment.md) via `party_id_from`
* [shipment](/tables/shipment.md) via `party_id_to`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `party_id`
* [shipment_receipt_role](/tables/shipment_receipt_role.md) via `party_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `carrier_party_id`
* [shopping_list](/tables/shopping_list.md) via `party_id`
* [subscription](/tables/subscription.md) via `originated_from_party_id`
* [subscription](/tables/subscription.md) via `party_id`
* [supplier_product](/tables/supplier_product.md) via `party_id`
* [supplier_product_feature](/tables/supplier_product_feature.md) via `party_id`
* [tax_authority](/tables/tax_authority.md) via `tax_auth_party_id`
* [tax_authority_gl_account](/tables/tax_authority_gl_account.md) via `organization_party_id`
* [time_entry](/tables/time_entry.md) via `party_id`
* [timesheet](/tables/timesheet.md) via `client_party_id`
* [timesheet](/tables/timesheet.md) via `party_id`
* [timesheet_role](/tables/timesheet_role.md) via `party_id`
* [user_login](/tables/user_login.md) via `party_id`
* [user_login_history](/tables/user_login_history.md) via `party_id`
* [variance_reason_gl_account](/tables/variance_reason_gl_account.md) via `organization_party_id`
* [vendor](/tables/vendor.md) via `party_id`
* [vendor_product](/tables/vendor_product.md) via `vendor_party_id`
* [web_user_preference](/tables/web_user_preference.md) via `party_id`
* [work_effort_event_reminder](/tables/work_effort_event_reminder.md) via `party_id`

# Examples

```sql
SELECT * FROM "public"."party" LIMIT 10;
```
