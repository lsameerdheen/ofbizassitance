---
type: PostgreSQL Table
title: public.product_facility
description: OFBiz facility_inventory table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_facility
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.product_facility

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `facility_id` | character varying(20) | no |  | PK |  |
| `minimum_stock` | numeric(18,6) | yes |  |  |  |
| `reorder_quantity` | numeric(18,6) | yes |  |  |  |
| `days_to_ship` | numeric(20,0) | yes |  |  |  |
| `replenish_method_enum_id` | character varying(20) | yes |  | FK |  |
| `last_inventory_count` | numeric(18,6) | yes |  |  |  |
| `requirement_method_enum_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `replenish_method_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `requirement_method_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Examples

```sql
SELECT * FROM "public"."product_facility" LIMIT 10;
```
