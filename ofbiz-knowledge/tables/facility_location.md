---
type: PostgreSQL Table
title: public.facility_location
description: OFBiz facility_inventory table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/facility_location
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.facility_location

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `facility_id` | character varying(20) | no |  | PK |  |
| `location_seq_id` | character varying(20) | no |  | PK |  |
| `location_type_enum_id` | character varying(20) | yes |  | FK |  |
| `area_id` | character varying(20) | yes |  |  |  |
| `aisle_id` | character varying(20) | yes |  |  |  |
| `section_id` | character varying(20) | yes |  |  |  |
| `level_id` | character varying(20) | yes |  |  |  |
| `position_id` | character varying(20) | yes |  |  |  |
| `geo_point_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `geo_point_id` references [geo_point](/tables/geo_point.md) (`geo_point_id`)
* `location_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Referenced by

* [facility_location_geo_point](/tables/facility_location_geo_point.md) via `facility_id, location_seq_id`
* [product_facility_location](/tables/product_facility_location.md) via `facility_id, location_seq_id`

# Examples

```sql
SELECT * FROM "public"."facility_location" LIMIT 10;
```
