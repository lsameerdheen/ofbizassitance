---
type: PostgreSQL Table
title: public.order_header
description: OFBiz order table with 34 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_header
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_header

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `order_type_id` | character varying(20) | yes |  | FK |  |
| `order_name` | character varying(100) | yes |  |  |  |
| `external_id` | character varying(20) | yes |  |  |  |
| `sales_channel_enum_id` | character varying(20) | yes |  | FK |  |
| `order_date` | timestamp with time zone | yes |  |  |  |
| `priority` | character(1) | yes |  |  |  |
| `entry_date` | timestamp with time zone | yes |  |  |  |
| `pick_sheet_printed_date` | timestamp with time zone | yes |  |  |  |
| `visit_id` | character varying(20) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `created_by` | character varying(255) | yes |  | FK |  |
| `first_attempt_order_id` | character varying(20) | yes |  |  |  |
| `currency_uom` | character varying(20) | yes |  | FK |  |
| `sync_status_id` | character varying(20) | yes |  | FK |  |
| `billing_account_id` | character varying(20) | yes |  | FK |  |
| `origin_facility_id` | character varying(20) | yes |  | FK |  |
| `web_site_id` | character varying(20) | yes |  | FK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `agreement_id` | character varying(20) | yes |  |  |  |
| `terminal_id` | character varying(60) | yes |  |  |  |
| `transaction_id` | character varying(60) | yes |  |  |  |
| `auto_order_shopping_list_id` | character varying(20) | yes |  | FK |  |
| `needs_inventory_issuance` | character(1) | yes |  |  |  |
| `is_rush_order` | character(1) | yes |  |  |  |
| `internal_code` | character varying(60) | yes |  |  |  |
| `remaining_sub_total` | numeric(18,2) | yes |  |  |  |
| `grand_total` | numeric(18,2) | yes |  |  |  |
| `is_viewed` | character(1) | yes |  |  |  |
| `invoice_per_shipment` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `auto_order_shopping_list_id` references [shopping_list](/tables/shopping_list.md) (`shopping_list_id`)
* `billing_account_id` references [billing_account](/tables/billing_account.md) (`billing_account_id`)
* `created_by` references [user_login](/tables/user_login.md) (`user_login_id`)
* `currency_uom` references [uom](/tables/uom.md) (`uom_id`)
* `origin_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `sales_channel_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `sync_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `order_type_id` references [order_type](/tables/order_type.md) (`order_type_id`)
* `web_site_id` references [web_site](/tables/web_site.md) (`web_site_id`)

# Referenced by

* [allocation_plan_item](/tables/allocation_plan_item.md) via `order_id`
* [communication_event_order](/tables/communication_event_order.md) via `order_id`
* [fixed_asset](/tables/fixed_asset.md) via `acquire_order_id`
* [fixed_asset_maint](/tables/fixed_asset_maint.md) via `purchase_order_id`
* [fixed_asset_maint_order](/tables/fixed_asset_maint_order.md) via `order_id`
* [gift_card_fulfillment](/tables/gift_card_fulfillment.md) via `order_id`
* [order_adjustment](/tables/order_adjustment.md) via `order_id`
* [order_attribute](/tables/order_attribute.md) via `order_id`
* [order_contact_mech](/tables/order_contact_mech.md) via `order_id`
* [order_content](/tables/order_content.md) via `order_id`
* [order_delivery_schedule](/tables/order_delivery_schedule.md) via `order_id`
* [order_header_note](/tables/order_header_note.md) via `order_id`
* [order_header_work_effort](/tables/order_header_work_effort.md) via `order_id`
* [order_item](/tables/order_item.md) via `order_id`
* [order_item_assoc](/tables/order_item_assoc.md) via `order_id`
* [order_item_assoc](/tables/order_item_assoc.md) via `to_order_id`
* [order_item_billing](/tables/order_item_billing.md) via `order_id`
* [order_item_group](/tables/order_item_group.md) via `order_id`
* [order_item_role](/tables/order_item_role.md) via `order_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `order_id`
* [order_item_ship_group_assoc](/tables/order_item_ship_group_assoc.md) via `order_id`
* [order_notification](/tables/order_notification.md) via `order_id`
* [order_payment_preference](/tables/order_payment_preference.md) via `order_id`
* [order_product_promo_code](/tables/order_product_promo_code.md) via `order_id`
* [order_requirement_commitment](/tables/order_requirement_commitment.md) via `order_id`
* [order_role](/tables/order_role.md) via `order_id`
* [order_shipment](/tables/order_shipment.md) via `order_id`
* [order_status](/tables/order_status.md) via `order_id`
* [order_term](/tables/order_term.md) via `order_id`
* [product_order_item](/tables/product_order_item.md) via `engagement_id`
* [product_order_item](/tables/product_order_item.md) via `order_id`
* [product_promo_use](/tables/product_promo_use.md) via `order_id`
* [return_item](/tables/return_item.md) via `order_id`
* [return_item_response](/tables/return_item_response.md) via `replacement_order_id`
* [shipment](/tables/shipment.md) via `primary_order_id`
* [tracking_code_order](/tables/tracking_code_order.md) via `order_id`
* [tracking_code_order_return](/tables/tracking_code_order_return.md) via `order_id`
* [work_order_item_fulfillment](/tables/work_order_item_fulfillment.md) via `order_id`

# Examples

```sql
SELECT * FROM "public"."order_header" LIMIT 10;
```
