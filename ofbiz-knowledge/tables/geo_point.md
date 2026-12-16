---
type: PostgreSQL Table
title: public.geo_point
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/geo_point
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.geo_point

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `geo_point_id` | character varying(20) | no |  | PK |  |
| `geo_point_type_enum_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `data_source_id` | character varying(20) | yes |  | FK |  |
| `latitude` | numeric(18,6) | no |  |  |  |
| `longitude` | numeric(18,6) | no |  |  |  |
| `elevation` | numeric(18,6) | yes |  |  |  |
| `elevation_uom_id` | character varying(20) | yes |  | FK |  |
| `information` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)
* `geo_point_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `elevation_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [container_geo_point](/tables/container_geo_point.md) via `geo_point_id`
* [facility](/tables/facility.md) via `geo_point_id`
* [facility_location](/tables/facility_location.md) via `geo_point_id`
* [facility_location_geo_point](/tables/facility_location_geo_point.md) via `geo_point_id`
* [fixed_asset_geo_point](/tables/fixed_asset_geo_point.md) via `geo_point_id`
* [party_geo_point](/tables/party_geo_point.md) via `geo_point_id`
* [postal_address](/tables/postal_address.md) via `geo_point_id`

# Examples

```sql
SELECT * FROM "public"."geo_point" LIMIT 10;
```
