---
type: PostgreSQL Table
title: public.inventory_item_type
description: OFBiz facility_inventory table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item_type
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_item_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_item_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [inventory_item_type](/tables/inventory_item_type.md) (`inventory_item_type_id`)

# Referenced by

* [facility](/tables/facility.md) via `default_inventory_item_type_id`
* [inventory_item](/tables/inventory_item.md) via `inventory_item_type_id`
* [inventory_item_type](/tables/inventory_item_type.md) via `parent_type_id`
* [inventory_item_type_attr](/tables/inventory_item_type_attr.md) via `inventory_item_type_id`
* [product](/tables/product.md) via `inventory_item_type_id`

# Examples

```sql
SELECT * FROM "public"."inventory_item_type" LIMIT 10;
```
