---
type: PostgreSQL Table
title: public.physical_inventory
description: OFBiz facility_inventory table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/physical_inventory
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.physical_inventory

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `physical_inventory_id` | character varying(20) | no |  | PK |  |
| `physical_inventory_date` | timestamp with time zone | yes |  |  |  |
| `party_id` | character varying(20) | yes |  |  |  |
| `general_comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `physical_inventory_id`
* [inventory_item_detail](/tables/inventory_item_detail.md) via `physical_inventory_id`
* [inventory_item_variance](/tables/inventory_item_variance.md) via `physical_inventory_id`

# Examples

```sql
SELECT * FROM "public"."physical_inventory" LIMIT 10;
```
