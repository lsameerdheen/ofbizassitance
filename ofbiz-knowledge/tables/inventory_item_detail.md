---
type: PostgreSQL Table
title: public.inventory_item_detail
description: OFBiz facility_inventory table with 26 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item_detail
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_item_detail

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_item_id` | character varying(20) | no |  | PK |  |
| `inventory_item_detail_seq_id` | character varying(20) | no |  | PK |  |
| `effective_date` | timestamp with time zone | yes |  |  |  |
| `quantity_on_hand_diff` | numeric(18,6) | yes |  |  |  |
| `available_to_promise_diff` | numeric(18,6) | yes |  |  |  |
| `accounting_quantity_diff` | numeric(18,6) | yes |  |  |  |
| `unit_cost` | numeric(18,6) | yes |  |  |  |
| `order_id` | character varying(20) | yes |  |  |  |
| `order_item_seq_id` | character varying(20) | yes |  |  |  |
| `ship_group_seq_id` | character varying(20) | yes |  |  |  |
| `shipment_id` | character varying(20) | yes |  |  |  |
| `shipment_item_seq_id` | character varying(20) | yes |  |  |  |
| `return_id` | character varying(20) | yes |  |  |  |
| `return_item_seq_id` | character varying(20) | yes |  |  |  |
| `work_effort_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `maint_hist_seq_id` | character varying(20) | yes |  | FK |  |
| `item_issuance_id` | character varying(20) | yes |  | FK |  |
| `receipt_id` | character varying(20) | yes |  | FK |  |
| `physical_inventory_id` | character varying(20) | yes |  | FK |  |
| `reason_enum_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_id, maint_hist_seq_id` references [fixed_asset_maint](/tables/fixed_asset_maint.md) (`fixed_asset_id, maint_hist_seq_id`)
* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `item_issuance_id` references [item_issuance](/tables/item_issuance.md) (`item_issuance_id`)
* `physical_inventory_id` references [physical_inventory](/tables/physical_inventory.md) (`physical_inventory_id`)
* `reason_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `receipt_id` references [shipment_receipt](/tables/shipment_receipt.md) (`receipt_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."inventory_item_detail" LIMIT 10;
```
