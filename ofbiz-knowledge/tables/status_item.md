---
type: PostgreSQL Table
title: public.status_item
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/status_item
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 276
---

# public.status_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `status_id` | character varying(20) | no |  | PK |  |
| `status_type_id` | character varying(20) | yes |  | FK |  |
| `status_code` | character varying(60) | yes |  |  |  |
| `sequence_id` | character varying(20) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `status_type_id` references [status_type](/tables/status_type.md) (`status_type_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `group_status_id`
* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `reconcile_status_id`
* [agreement_status](/tables/agreement_status.md) via `status_id`
* [allocation_plan_header](/tables/allocation_plan_header.md) via `status_id`
* [allocation_plan_item](/tables/allocation_plan_item.md) via `status_id`
* [budget_status](/tables/budget_status.md) via `status_id`
* [communication_event](/tables/communication_event.md) via `status_id`
* [communication_event_role](/tables/communication_event_role.md) via `status_id`
* [contact_list_comm_status](/tables/contact_list_comm_status.md) via `status_id`
* [contact_list_party](/tables/contact_list_party.md) via `status_id`
* [content](/tables/content.md) via `status_id`
* [content_approval](/tables/content_approval.md) via `approval_status_id`
* [content_purpose_operation](/tables/content_purpose_operation.md) via `status_id`
* [cust_request](/tables/cust_request.md) via `status_id`
* [cust_request_item](/tables/cust_request_item.md) via `status_id`
* [cust_request_status](/tables/cust_request_status.md) via `status_id`
* [data_resource](/tables/data_resource.md) via `status_id`
* [empl_leave](/tables/empl_leave.md) via `leave_status`
* [empl_position](/tables/empl_position.md) via `status_id`
* [example](/tables/example.md) via `status_id`
* [example_status](/tables/example_status.md) via `status_id`
* [fin_account_status](/tables/fin_account_status.md) via `status_id`
* [fin_account_trans](/tables/fin_account_trans.md) via `status_id`
* [fixed_asset_maint](/tables/fixed_asset_maint.md) via `status_id`
* [gl_reconciliation](/tables/gl_reconciliation.md) via `status_id`
* [inventory_item](/tables/inventory_item.md) via `status_id`
* [inventory_item_status](/tables/inventory_item_status.md) via `status_id`
* [inventory_transfer](/tables/inventory_transfer.md) via `status_id`
* [invoice](/tables/invoice.md) via `status_id`
* [invoice_status](/tables/invoice_status.md) via `status_id`
* [job_sandbox](/tables/job_sandbox.md) via `status_id`
* [job_tracker](/tables/job_tracker.md) via `status_id`
* [marketing_campaign](/tables/marketing_campaign.md) via `status_id`
* [mrp_run_log](/tables/mrp_run_log.md) via `run_status_id`
* [order_delivery_schedule](/tables/order_delivery_schedule.md) via `status_id`
* [order_header](/tables/order_header.md) via `status_id`
* [order_header](/tables/order_header.md) via `sync_status_id`
* [order_item](/tables/order_item.md) via `status_id`
* [order_item](/tables/order_item.md) via `sync_status_id`
* [order_payment_preference](/tables/order_payment_preference.md) via `status_id`
* [order_status](/tables/order_status.md) via `status_id`
* [party](/tables/party.md) via `status_id`
* [party_fixed_asset_assignment](/tables/party_fixed_asset_assignment.md) via `status_id`
* [party_invitation](/tables/party_invitation.md) via `status_id`
* [party_qual](/tables/party_qual.md) via `status_id`
* [party_qual](/tables/party_qual.md) via `verif_status_id`
* [party_relationship](/tables/party_relationship.md) via `status_id`
* [party_status](/tables/party_status.md) via `status_id`
* [payment](/tables/payment.md) via `status_id`
* [picklist](/tables/picklist.md) via `status_id`
* [picklist_item](/tables/picklist_item.md) via `item_status_id`
* [picklist_status](/tables/picklist_status.md) via `status_id`
* [picklist_status](/tables/picklist_status.md) via `status_id_to`
* [picklist_status_history](/tables/picklist_status_history.md) via `status_id`
* [picklist_status_history](/tables/picklist_status_history.md) via `status_id_to`
* [product_group_order](/tables/product_group_order.md) via `status_id`
* [product_keyword_new](/tables/product_keyword_new.md) via `status_id`
* [product_review](/tables/product_review.md) via `status_id`
* [product_store](/tables/product_store.md) via `digital_item_approved_status`
* [product_store](/tables/product_store.md) via `header_approved_status`
* [product_store](/tables/product_store.md) via `header_cancel_status`
* [product_store](/tables/product_store.md) via `header_declined_status`
* [product_store](/tables/product_store.md) via `item_approved_status`
* [product_store](/tables/product_store.md) via `item_cancel_status`
* [product_store](/tables/product_store.md) via `item_declined_status`
* [quote](/tables/quote.md) via `status_id`
* [requirement](/tables/requirement.md) via `status_id`
* [requirement_status](/tables/requirement_status.md) via `status_id`
* [return_header](/tables/return_header.md) via `status_id`
* [return_item](/tables/return_item.md) via `expected_item_status`
* [return_item](/tables/return_item.md) via `status_id`
* [return_status](/tables/return_status.md) via `status_id`
* [shipment](/tables/shipment.md) via `status_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `carrier_service_status_id`
* [shipment_status](/tables/shipment_status.md) via `status_id`
* [status_valid_change](/tables/status_valid_change.md) via `status_id`
* [status_valid_change](/tables/status_valid_change.md) via `status_id_to`
* [survey_response](/tables/survey_response.md) via `status_id`
* [testing_status](/tables/testing_status.md) via `status_id`
* [timesheet](/tables/timesheet.md) via `status_id`
* [work_effort](/tables/work_effort.md) via `current_status_id`
* [work_effort_fixed_asset_assign](/tables/work_effort_fixed_asset_assign.md) via `availability_status_id`
* [work_effort_fixed_asset_assign](/tables/work_effort_fixed_asset_assign.md) via `status_id`
* [work_effort_good_standard](/tables/work_effort_good_standard.md) via `status_id`
* [work_effort_inventory_assign](/tables/work_effort_inventory_assign.md) via `status_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `availability_status_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `status_id`
* [work_effort_review](/tables/work_effort_review.md) via `status_id`
* [work_effort_status](/tables/work_effort_status.md) via `status_id`

# Examples

```sql
SELECT * FROM "public"."status_item" LIMIT 10;
```
