---
type: PostgreSQL Table
title: public.inventory_item_temp_res
description: OFBiz facility_inventory table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item_temp_res
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_item_temp_res

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `visit_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `product_store_id` | character varying(20) | no |  | PK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `reserved_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Examples

```sql
SELECT * FROM "public"."inventory_item_temp_res" LIMIT 10;
```
