---
type: PostgreSQL Table
title: public.fixed_asset_maint
description: OFBiz accounting table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset_maint
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset_maint

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `maint_hist_seq_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `product_maint_type_id` | character varying(20) | yes |  | FK |  |
| `product_maint_seq_id` | character varying(20) | yes |  |  |  |
| `schedule_work_effort_id` | character varying(20) | yes |  | FK |  |
| `interval_quantity` | numeric(18,6) | yes |  |  |  |
| `interval_uom_id` | character varying(20) | yes |  | FK |  |
| `interval_meter_type_id` | character varying(20) | yes |  | FK |  |
| `purchase_order_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `interval_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `interval_meter_type_id` references [product_meter_type](/tables/product_meter_type.md) (`product_meter_type_id`)
* `product_maint_type_id` references [product_maint_type](/tables/product_maint_type.md) (`product_maint_type_id`)
* `purchase_order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `schedule_work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [fixed_asset_meter](/tables/fixed_asset_meter.md) via `fixed_asset_id, maint_hist_seq_id`
* [inventory_item_detail](/tables/inventory_item_detail.md) via `fixed_asset_id, maint_hist_seq_id`
* [item_issuance](/tables/item_issuance.md) via `fixed_asset_id, maint_hist_seq_id`

# Examples

```sql
SELECT * FROM "public"."fixed_asset_maint" LIMIT 10;
```
