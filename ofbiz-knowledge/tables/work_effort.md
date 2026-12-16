---
type: PostgreSQL Table
title: public.work_effort
description: OFBiz workeffort table with 56 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort
tags: [ofbiz, workeffort, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: true
classified_by: rules
row_estimate: 53
---

# public.work_effort

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `work_effort_type_id` | character varying(20) | yes |  | FK |  |
| `current_status_id` | character varying(20) | yes |  | FK |  |
| `last_status_update` | timestamp with time zone | yes |  |  |  |
| `work_effort_purpose_type_id` | character varying(20) | yes |  | FK |  |
| `work_effort_parent_id` | character varying(20) | yes |  | FK |  |
| `scope_enum_id` | character varying(20) | yes |  | FK |  |
| `priority` | numeric(20,0) | yes |  |  |  |
| `percent_complete` | numeric(20,0) | yes |  |  |  |
| `work_effort_name` | character varying(100) | yes |  |  |  |
| `show_as_enum_id` | character varying(20) | yes |  |  |  |
| `send_notification_email` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `location_desc` | character varying(255) | yes |  |  |  |
| `estimated_start_date` | timestamp with time zone | yes |  |  |  |
| `estimated_completion_date` | timestamp with time zone | yes |  |  |  |
| `actual_start_date` | timestamp with time zone | yes |  |  |  |
| `actual_completion_date` | timestamp with time zone | yes |  |  |  |
| `estimated_milli_seconds` | double precision | yes |  |  |  |
| `estimated_setup_millis` | double precision | yes |  |  |  |
| `estimate_calc_method` | character varying(20) | yes |  | FK |  |
| `actual_milli_seconds` | double precision | yes |  |  |  |
| `actual_setup_millis` | double precision | yes |  |  |  |
| `total_milli_seconds_allowed` | double precision | yes |  |  |  |
| `total_money_allowed` | numeric(18,2) | yes |  |  |  |
| `money_uom_id` | character varying(20) | yes |  | FK |  |
| `special_terms` | character varying(255) | yes |  |  |  |
| `time_transparency` | numeric(20,0) | yes |  |  |  |
| `universal_id` | character varying(60) | yes |  |  |  |
| `source_reference_id` | character varying(60) | yes |  |  |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `info_url` | character varying(255) | yes |  |  |  |
| `recurrence_info_id` | character varying(20) | yes |  | FK |  |
| `temp_expr_id` | character varying(20) | yes |  | FK |  |
| `runtime_data_id` | character varying(20) | yes |  | FK |  |
| `note_id` | character varying(20) | yes |  | FK |  |
| `service_loader_name` | character varying(100) | yes |  |  |  |
| `quantity_to_produce` | numeric(18,6) | yes |  |  |  |
| `quantity_produced` | numeric(18,6) | yes |  |  |  |
| `quantity_rejected` | numeric(18,6) | yes |  |  |  |
| `reserv_persons` | numeric(18,6) | yes |  |  |  |
| `reserv2nd_p_p_perc` | numeric(18,6) | yes |  |  |  |
| `reserv_nth_p_p_perc` | numeric(18,6) | yes |  |  |  |
| `accommodation_map_id` | character varying(20) | yes |  | FK |  |
| `accommodation_spot_id` | character varying(20) | yes |  | FK |  |
| `revision_number` | numeric(20,0) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |

# Relationships

* `accommodation_map_id` references [accommodation_map](/tables/accommodation_map.md) (`accommodation_map_id`)
* `accommodation_spot_id` references [accommodation_spot](/tables/accommodation_spot.md) (`accommodation_spot_id`)
* `current_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `estimate_calc_method` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `money_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `note_id` references [note_data](/tables/note_data.md) (`note_id`)
* `work_effort_parent_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `work_effort_purpose_type_id` references [work_effort_purpose_type](/tables/work_effort_purpose_type.md) (`work_effort_purpose_type_id`)
* `recurrence_info_id` references [recurrence_info](/tables/recurrence_info.md) (`recurrence_info_id`)
* `runtime_data_id` references [runtime_data](/tables/runtime_data.md) (`runtime_data_id`)
* `scope_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `temp_expr_id` references [temporal_expression](/tables/temporal_expression.md) (`temp_expr_id`)
* `work_effort_type_id` references [work_effort_type](/tables/work_effort_type.md) (`work_effort_type_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `work_effort_id`
* [agreement_work_effort_applic](/tables/agreement_work_effort_applic.md) via `work_effort_id`
* [communication_event_work_eff](/tables/communication_event_work_eff.md) via `work_effort_id`
* [cost_component](/tables/cost_component.md) via `work_effort_id`
* [cust_request_item_work_effort](/tables/cust_request_item_work_effort.md) via `work_effort_id`
* [cust_request_work_effort](/tables/cust_request_work_effort.md) via `work_effort_id`
* [fixed_asset_maint](/tables/fixed_asset_maint.md) via `schedule_work_effort_id`
* [inventory_item_detail](/tables/inventory_item_detail.md) via `work_effort_id`
* [order_header_work_effort](/tables/order_header_work_effort.md) via `work_effort_id`
* [person_training](/tables/person_training.md) via `work_effort_id`
* [product_assoc](/tables/product_assoc.md) via `routing_work_effort_id`
* [product_maint](/tables/product_maint.md) via `maint_template_work_effort_id`
* [quote_item](/tables/quote_item.md) via `work_effort_id`
* [quote_work_effort](/tables/quote_work_effort.md) via `work_effort_id`
* [rate_amount](/tables/rate_amount.md) via `work_effort_id`
* [sales_opportunity_work_effort](/tables/sales_opportunity_work_effort.md) via `work_effort_id`
* [shipment](/tables/shipment.md) via `estimated_arrival_work_eff_id`
* [shipment](/tables/shipment.md) via `estimated_ship_work_eff_id`
* [shopping_list_work_effort](/tables/shopping_list_work_effort.md) via `work_effort_id`
* [time_entry](/tables/time_entry.md) via `work_effort_id`
* [work_effort](/tables/work_effort.md) via `work_effort_parent_id`
* [work_effort_assoc](/tables/work_effort_assoc.md) via `work_effort_id_from`
* [work_effort_assoc](/tables/work_effort_assoc.md) via `work_effort_id_to`
* [work_effort_attribute](/tables/work_effort_attribute.md) via `work_effort_id`
* [work_effort_billing](/tables/work_effort_billing.md) via `work_effort_id`
* [work_effort_contact_mech_new](/tables/work_effort_contact_mech_new.md) via `work_effort_id`
* [work_effort_content](/tables/work_effort_content.md) via `work_effort_id`
* [work_effort_cost_calc](/tables/work_effort_cost_calc.md) via `work_effort_id`
* [work_effort_deliverable_prod](/tables/work_effort_deliverable_prod.md) via `work_effort_id`
* [work_effort_event_reminder](/tables/work_effort_event_reminder.md) via `work_effort_id`
* [work_effort_fixed_asset_assign](/tables/work_effort_fixed_asset_assign.md) via `work_effort_id`
* [work_effort_fixed_asset_std](/tables/work_effort_fixed_asset_std.md) via `work_effort_id`
* [work_effort_good_standard](/tables/work_effort_good_standard.md) via `work_effort_id`
* [work_effort_ical_data](/tables/work_effort_ical_data.md) via `work_effort_id`
* [work_effort_inv_res](/tables/work_effort_inv_res.md) via `work_effort_id`
* [work_effort_inventory_assign](/tables/work_effort_inventory_assign.md) via `work_effort_id`
* [work_effort_inventory_produced](/tables/work_effort_inventory_produced.md) via `work_effort_id`
* [work_effort_keyword](/tables/work_effort_keyword.md) via `work_effort_id`
* [work_effort_note](/tables/work_effort_note.md) via `work_effort_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `work_effort_id`
* [work_effort_review](/tables/work_effort_review.md) via `work_effort_id`
* [work_effort_skill_standard](/tables/work_effort_skill_standard.md) via `work_effort_id`
* [work_effort_status](/tables/work_effort_status.md) via `work_effort_id`
* [work_effort_survey_appl](/tables/work_effort_survey_appl.md) via `work_effort_id`
* [work_effort_trans_box](/tables/work_effort_trans_box.md) via `process_work_effort_id`
* [work_order_item_fulfillment](/tables/work_order_item_fulfillment.md) via `work_effort_id`
* [work_requirement_fulfillment](/tables/work_requirement_fulfillment.md) via `work_effort_id`

# Examples

```sql
SELECT * FROM "public"."work_effort" LIMIT 10;
```
