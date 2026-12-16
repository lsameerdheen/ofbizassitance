---
type: PostgreSQL Table
title: public.container_geo_point
description: OFBiz facility_inventory table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/container_geo_point
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.container_geo_point

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `container_id` | character varying(20) | no |  | PK |  |
| `geo_point_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `container_id` references [container](/tables/container.md) (`container_id`)
* `geo_point_id` references [geo_point](/tables/geo_point.md) (`geo_point_id`)

# Examples

```sql
SELECT * FROM "public"."container_geo_point" LIMIT 10;
```
