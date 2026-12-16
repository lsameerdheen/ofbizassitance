---
type: PostgreSQL Table
title: public.item_issuance
description: OFBiz other table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/item_issuance
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.item_issuance

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `item_issuance_id` | character varying(20) | no |  | PK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `ship_group_seq_id` | character varying(20) | yes |  |  |  |
| `inventory_item_id` | character varying(20) | yes |  | FK |  |
| `shipment_id` | character varying(20) | yes |  | FK |  |
| `shipment_item_seq_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `maint_hist_seq_id` | character varying(20) | yes |  | FK |  |
| `issued_date_time` | timestamp with time zone | yes |  |  |  |
| `issued_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `cancel_quantity` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_id, maint_hist_seq_id` references [fixed_asset_maint](/tables/fixed_asset_maint.md) (`fixed_asset_id, maint_hist_seq_id`)
* `issued_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `shipment_id, shipment_item_seq_id` references [shipment_item](/tables/shipment_item.md) (`shipment_id, shipment_item_seq_id`)

# Referenced by

* [inventory_item_detail](/tables/inventory_item_detail.md) via `item_issuance_id`
* [inventory_transfer](/tables/inventory_transfer.md) via `item_issuance_id`
* [item_issuance_role](/tables/item_issuance_role.md) via `item_issuance_id`
* [order_item_billing](/tables/order_item_billing.md) via `item_issuance_id`

# Examples

```sql
SELECT * FROM "public"."item_issuance" LIMIT 10;
```
