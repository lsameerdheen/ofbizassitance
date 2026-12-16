---
type: PostgreSQL Table
title: public.inventory_item_attribute
description: OFBiz facility_inventory table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item_attribute
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_item_attribute

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_item_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `attr_value` | character varying(255) | yes |  |  |  |
| `attr_description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)

# Examples

```sql
SELECT * FROM "public"."inventory_item_attribute" LIMIT 10;
```
