---
type: PostgreSQL Table
title: public.inventory_item_variance
description: OFBiz facility_inventory table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item_variance
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_item_variance

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_item_id` | character varying(20) | no |  | PK |  |
| `physical_inventory_id` | character varying(20) | no |  | PK |  |
| `variance_reason_id` | character varying(20) | yes |  | FK |  |
| `available_to_promise_var` | numeric(18,6) | yes |  |  |  |
| `quantity_on_hand_var` | numeric(18,6) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `physical_inventory_id` references [physical_inventory](/tables/physical_inventory.md) (`physical_inventory_id`)
* `variance_reason_id` references [variance_reason](/tables/variance_reason.md) (`variance_reason_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `inventory_item_id, physical_inventory_id`

# Examples

```sql
SELECT * FROM "public"."inventory_item_variance" LIMIT 10;
```
