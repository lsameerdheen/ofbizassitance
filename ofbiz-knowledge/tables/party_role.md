---
type: PostgreSQL Table
title: public.party_role
description: OFBiz party table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_role
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
row_estimate: 274
---

# public.party_role

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)

# Referenced by

* [agreement](/tables/agreement.md) via `party_id_from, role_type_id_from`
* [agreement](/tables/agreement.md) via `party_id_to, role_type_id_to`
* [agreement_role](/tables/agreement_role.md) via `party_id, role_type_id`
* [billing_account_role](/tables/billing_account_role.md) via `party_id, role_type_id`
* [budget_role](/tables/budget_role.md) via `party_id, role_type_id`
* [carrier_shipment_method](/tables/carrier_shipment_method.md) via `party_id, role_type_id`
* [communication_event_role](/tables/communication_event_role.md) via `party_id, role_type_id`
* [content_role](/tables/content_role.md) via `party_id, role_type_id`
* [cust_request_party](/tables/cust_request_party.md) via `party_id, role_type_id`
* [data_resource_role](/tables/data_resource_role.md) via `party_id, role_type_id`
* [employment](/tables/employment.md) via `party_id_from, role_type_id_from`
* [employment](/tables/employment.md) via `party_id_to, role_type_id_to`
* [facility_group_role](/tables/facility_group_role.md) via `party_id, role_type_id`
* [facility_party](/tables/facility_party.md) via `party_id, role_type_id`
* [fin_account_role](/tables/fin_account_role.md) via `party_id, role_type_id`
* [gl_account_role](/tables/gl_account_role.md) via `party_id, role_type_id`
* [invoice_role](/tables/invoice_role.md) via `party_id, role_type_id`
* [item_issuance_role](/tables/item_issuance_role.md) via `party_id, role_type_id`
* [marketing_campaign_role](/tables/marketing_campaign_role.md) via `party_id, role_type_id`
* [order_item_role](/tables/order_item_role.md) via `party_id, role_type_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `carrier_party_id, carrier_role_type_id`
* [order_role](/tables/order_role.md) via `party_id, role_type_id`
* [party_benefit](/tables/party_benefit.md) via `party_id_from, role_type_id_from`
* [party_benefit](/tables/party_benefit.md) via `party_id_to, role_type_id_to`
* [party_contact_mech](/tables/party_contact_mech.md) via `party_id, role_type_id`
* [party_fixed_asset_assignment](/tables/party_fixed_asset_assignment.md) via `party_id, role_type_id`
* [party_gl_account](/tables/party_gl_account.md) via `party_id, role_type_id`
* [party_relationship](/tables/party_relationship.md) via `party_id_from, role_type_id_from`
* [party_relationship](/tables/party_relationship.md) via `party_id_to, role_type_id_to`
* [payroll_preference](/tables/payroll_preference.md) via `party_id, role_type_id`
* [perf_review](/tables/perf_review.md) via `employee_party_id, employee_role_type_id`
* [perf_review_item](/tables/perf_review_item.md) via `employee_party_id, employee_role_type_id`
* [performance_note](/tables/performance_note.md) via `party_id, role_type_id`
* [picklist_role](/tables/picklist_role.md) via `party_id, role_type_id`
* [prod_catalog_role](/tables/prod_catalog_role.md) via `party_id, role_type_id`
* [product_category_role](/tables/product_category_role.md) via `party_id, role_type_id`
* [product_role](/tables/product_role.md) via `party_id, role_type_id`
* [product_store_group_role](/tables/product_store_group_role.md) via `party_id, role_type_id`
* [product_store_role](/tables/product_store_role.md) via `party_id, role_type_id`
* [quote_role](/tables/quote_role.md) via `party_id, role_type_id`
* [requirement_role](/tables/requirement_role.md) via `party_id, role_type_id`
* [sales_opportunity_role](/tables/sales_opportunity_role.md) via `party_id, role_type_id`
* [segment_group_role](/tables/segment_group_role.md) via `party_id, role_type_id`
* [shipment_receipt_role](/tables/shipment_receipt_role.md) via `party_id, role_type_id`
* [timesheet_role](/tables/timesheet_role.md) via `party_id, role_type_id`
* [web_site_role](/tables/web_site_role.md) via `party_id, role_type_id`
* [work_effort_party_assignment](/tables/work_effort_party_assignment.md) via `party_id, role_type_id`

# Examples

```sql
SELECT * FROM "public"."party_role" LIMIT 10;
```
