---
type: PostgreSQL Table
title: public.container
description: OFBiz facility_inventory table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/container
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.container

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `container_id` | character varying(20) | no |  | PK |  |
| `container_type_id` | character varying(20) | yes |  | FK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `container_type_id` references [container_type](/tables/container_type.md) (`container_type_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)

# Referenced by

* [container_geo_point](/tables/container_geo_point.md) via `container_id`
* [inventory_item](/tables/inventory_item.md) via `container_id`
* [inventory_transfer](/tables/inventory_transfer.md) via `container_id`
* [inventory_transfer](/tables/inventory_transfer.md) via `container_id_to`

# Examples

```sql
SELECT * FROM "public"."container" LIMIT 10;
```
