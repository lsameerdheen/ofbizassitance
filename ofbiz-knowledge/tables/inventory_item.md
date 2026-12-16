---
type: PostgreSQL Table
title: public.inventory_item
description: OFBiz facility_inventory table with 30 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
row_estimate: 26
---

# public.inventory_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_item_id` | character varying(20) | no |  | PK |  |
| `inventory_item_type_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `owner_party_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `datetime_received` | timestamp with time zone | yes |  |  |  |
| `datetime_manufactured` | timestamp with time zone | yes |  |  |  |
| `expire_date` | timestamp with time zone | yes |  |  |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `container_id` | character varying(20) | yes |  | FK |  |
| `lot_id` | character varying(20) | yes |  | FK |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `bin_number` | character varying(20) | yes |  |  |  |
| `location_seq_id` | character varying(20) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `quantity_on_hand_total` | numeric(18,6) | yes |  |  |  |
| `available_to_promise_total` | numeric(18,6) | yes |  |  |  |
| `accounting_quantity_total` | numeric(18,6) | yes |  |  |  |
| `serial_number` | character varying(255) | yes |  |  |  |
| `soft_identifier` | character varying(255) | yes |  |  |  |
| `activation_number` | character varying(255) | yes |  |  |  |
| `activation_valid_thru` | timestamp with time zone | yes |  |  |  |
| `unit_cost` | numeric(18,6) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `container_id` references [container](/tables/container.md) (`container_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `lot_id` references [lot](/tables/lot.md) (`lot_id`)
* `owner_party_id` references [party](/tables/party.md) (`party_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `inventory_item_type_id` references [inventory_item_type](/tables/inventory_item_type.md) (`inventory_item_type_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `inventory_item_id`
* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `inventory_item_id`
* [inventory_item_attribute](/tables/inventory_item_attribute.md) via `inventory_item_id`
* [inventory_item_detail](/tables/inventory_item_detail.md) via `inventory_item_id`
* [inventory_item_label_appl](/tables/inventory_item_label_appl.md) via `inventory_item_id`
* [inventory_item_status](/tables/inventory_item_status.md) via `inventory_item_id`
* [inventory_item_variance](/tables/inventory_item_variance.md) via `inventory_item_id`
* [inventory_transfer](/tables/inventory_transfer.md) via `inventory_item_id`
* [invoice_item](/tables/invoice_item.md) via `inventory_item_id`
* [item_issuance](/tables/item_issuance.md) via `inventory_item_id`
* [order_item](/tables/order_item.md) via `from_inventory_item_id`
* [order_item_ship_grp_inv_res](/tables/order_item_ship_grp_inv_res.md) via `inventory_item_id`
* [picklist_item](/tables/picklist_item.md) via `inventory_item_id`
* [shipment_receipt](/tables/shipment_receipt.md) via `inventory_item_id`
* [subscription](/tables/subscription.md) via `inventory_item_id`
* [work_effort_inv_res](/tables/work_effort_inv_res.md) via `inventory_item_id`
* [work_effort_inventory_assign](/tables/work_effort_inventory_assign.md) via `inventory_item_id`
* [work_effort_inventory_produced](/tables/work_effort_inventory_produced.md) via `inventory_item_id`

# Examples

```sql
SELECT * FROM "public"."inventory_item" LIMIT 10;
```
