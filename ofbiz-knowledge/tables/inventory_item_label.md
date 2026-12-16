---
type: PostgreSQL Table
title: public.inventory_item_label
description: OFBiz facility_inventory table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item_label
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_item_label

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_item_label_id` | character varying(20) | no |  | PK |  |
| `inventory_item_label_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `inventory_item_label_type_id` references [inventory_item_label_type](/tables/inventory_item_label_type.md) (`inventory_item_label_type_id`)

# Referenced by

* [inventory_item_label_appl](/tables/inventory_item_label_appl.md) via `inventory_item_label_id`

# Examples

```sql
SELECT * FROM "public"."inventory_item_label" LIMIT 10;
```
