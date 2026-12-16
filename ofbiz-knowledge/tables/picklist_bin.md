---
type: PostgreSQL Table
title: public.picklist_bin
description: OFBiz shipment table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/picklist_bin
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.picklist_bin

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `picklist_bin_id` | character varying(20) | no |  | PK |  |
| `picklist_id` | character varying(20) | yes |  | FK |  |
| `bin_location_number` | numeric(20,0) | yes |  |  |  |
| `primary_order_id` | character varying(20) | yes |  | FK |  |
| `primary_ship_group_seq_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `primary_order_id, primary_ship_group_seq_id` references [order_item_ship_group](/tables/order_item_ship_group.md) (`order_id, ship_group_seq_id`)
* `picklist_id` references [picklist](/tables/picklist.md) (`picklist_id`)

# Referenced by

* [picklist_item](/tables/picklist_item.md) via `picklist_bin_id`
* [shipment](/tables/shipment.md) via `picklist_bin_id`

# Examples

```sql
SELECT * FROM "public"."picklist_bin" LIMIT 10;
```
