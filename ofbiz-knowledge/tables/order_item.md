---
type: PostgreSQL Table
title: public.order_item
description: OFBiz order table with 61 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_item
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `order_item_seq_id` | character varying(20) | no |  | PK |  |
| `external_id` | character varying(20) | yes |  |  |  |
| `order_item_type_id` | character varying(20) | yes |  | FK |  |
| `order_item_group_seq_id` | character varying(20) | yes |  | FK |  |
| `is_item_group_primary` | character(1) | yes |  |  |  |
| `from_inventory_item_id` | character varying(20) | yes |  | FK |  |
| `budget_id` | character varying(20) | yes |  |  |  |
| `budget_item_seq_id` | character varying(20) | yes |  |  |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `supplier_product_id` | character varying(60) | yes |  |  |  |
| `product_feature_id` | character varying(20) | yes |  |  |  |
| `prod_catalog_id` | character varying(20) | yes |  |  |  |
| `product_category_id` | character varying(20) | yes |  |  |  |
| `is_promo` | character(1) | yes |  |  |  |
| `quote_id` | character varying(20) | yes |  | FK |  |
| `quote_item_seq_id` | character varying(20) | yes |  | FK |  |
| `shopping_list_id` | character varying(20) | yes |  |  |  |
| `shopping_list_item_seq_id` | character varying(20) | yes |  |  |  |
| `subscription_id` | character varying(20) | yes |  |  |  |
| `deployment_id` | character varying(20) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `cancel_quantity` | numeric(18,6) | yes |  |  |  |
| `selected_amount` | numeric(18,6) | yes |  |  |  |
| `unit_price` | numeric(18,3) | yes |  |  |  |
| `unit_list_price` | numeric(18,3) | yes |  |  |  |
| `unit_average_cost` | numeric(18,2) | yes |  |  |  |
| `unit_recurring_price` | numeric(18,2) | yes |  |  |  |
| `discount_rate` | numeric(18,6) | yes |  |  |  |
| `is_modified_price` | character(1) | yes |  |  |  |
| `recurring_freq_uom_id` | character varying(20) | yes |  | FK |  |
| `item_description` | character varying(255) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `corresponding_po_id` | character varying(20) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `sync_status_id` | character varying(20) | yes |  | FK |  |
| `estimated_ship_date` | timestamp with time zone | yes |  |  |  |
| `estimated_delivery_date` | timestamp with time zone | yes |  |  |  |
| `auto_cancel_date` | timestamp with time zone | yes |  |  |  |
| `dont_cancel_set_date` | timestamp with time zone | yes |  |  |  |
| `dont_cancel_set_user_login` | character varying(255) | yes |  | FK |  |
| `ship_before_date` | timestamp with time zone | yes |  |  |  |
| `ship_after_date` | timestamp with time zone | yes |  |  |  |
| `reserve_after_date` | timestamp with time zone | yes |  |  |  |
| `cancel_back_order_date` | timestamp with time zone | yes |  |  |  |
| `override_gl_account_id` | character varying(20) | yes |  | FK |  |
| `sales_opportunity_id` | character varying(20) | yes |  | FK |  |
| `change_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `supplier_gstin` | character varying(20) | yes |  |  |  |
| `hsn_code` | character varying(20) | yes |  |  |  |
| `igst_percent` | numeric(18,6) | yes |  |  |  |
| `igst_amount` | numeric(18,6) | yes |  |  |  |
| `cgst_percent` | numeric(18,6) | yes |  |  |  |
| `cgst_amount` | numeric(18,6) | yes |  |  |  |
| `sgst_percent` | numeric(18,6) | yes |  |  |  |
| `sgst_amount` | numeric(18,6) | yes |  |  |  |
| `gr_no` | character varying(20) | yes |  |  |  |

# Relationships

* `dont_cancel_set_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `from_inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `order_id, order_item_group_seq_id` references [order_item_group](/tables/order_item_group.md) (`order_id, order_item_group_seq_id`)
* `override_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `order_item_type_id` references [order_item_type](/tables/order_item_type.md) (`order_item_type_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `quote_id, quote_item_seq_id` references [quote_item](/tables/quote_item.md) (`quote_id, quote_item_seq_id`)
* `recurring_freq_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `sales_opportunity_id` references [sales_opportunity](/tables/sales_opportunity.md) (`sales_opportunity_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `sync_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `change_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Referenced by

* [allocation_plan_item](/tables/allocation_plan_item.md) via `order_id, order_item_seq_id`
* [fin_account_trans](/tables/fin_account_trans.md) via `order_id, order_item_seq_id`
* [fixed_asset](/tables/fixed_asset.md) via `acquire_order_id, acquire_order_item_seq_id`
* [gift_card_fulfillment](/tables/gift_card_fulfillment.md) via `order_id, order_item_seq_id`
* [item_issuance](/tables/item_issuance.md) via `order_id, order_item_seq_id`
* [order_item_attribute](/tables/order_item_attribute.md) via `order_id, order_item_seq_id`
* [order_item_billing](/tables/order_item_billing.md) via `order_id, order_item_seq_id`
* [order_item_change](/tables/order_item_change.md) via `order_id, order_item_seq_id`
* [order_item_contact_mech](/tables/order_item_contact_mech.md) via `order_id, order_item_seq_id`
* [order_item_group_order](/tables/order_item_group_order.md) via `order_id, order_item_seq_id`
* [order_item_price_info](/tables/order_item_price_info.md) via `order_id, order_item_seq_id`
* [order_item_role](/tables/order_item_role.md) via `order_id, order_item_seq_id`
* [order_item_ship_group_assoc](/tables/order_item_ship_group_assoc.md) via `order_id, order_item_seq_id`
* [order_item_ship_grp_inv_res](/tables/order_item_ship_grp_inv_res.md) via `order_id, order_item_seq_id`
* [order_requirement_commitment](/tables/order_requirement_commitment.md) via `order_id, order_item_seq_id`
* [picklist_item](/tables/picklist_item.md) via `order_id, order_item_seq_id`
* [product_order_item](/tables/product_order_item.md) via `engagement_id, engagement_item_seq_id`
* [product_order_item](/tables/product_order_item.md) via `order_id, order_item_seq_id`
* [return_item](/tables/return_item.md) via `order_id, order_item_seq_id`
* [shipment_receipt](/tables/shipment_receipt.md) via `order_id, order_item_seq_id`
* [subscription](/tables/subscription.md) via `order_id, order_item_seq_id`
* [work_order_item_fulfillment](/tables/work_order_item_fulfillment.md) via `order_id, order_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."order_item" LIMIT 10;
```
