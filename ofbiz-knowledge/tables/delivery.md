---
type: PostgreSQL Table
title: public.delivery
description: OFBiz shipment table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/delivery
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.delivery

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `delivery_id` | character varying(20) | no |  | PK |  |
| `origin_facility_id` | character varying(20) | yes |  | FK |  |
| `dest_facility_id` | character varying(20) | yes |  | FK |  |
| `actual_start_date` | timestamp with time zone | yes |  |  |  |
| `actual_arrival_date` | timestamp with time zone | yes |  |  |  |
| `estimated_start_date` | timestamp with time zone | yes |  |  |  |
| `estimated_arrival_date` | timestamp with time zone | yes |  |  |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `start_mileage` | numeric(18,6) | yes |  |  |  |
| `end_mileage` | numeric(18,6) | yes |  |  |  |
| `fuel_used` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `dest_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `origin_facility_id` references [facility](/tables/facility.md) (`facility_id`)

# Referenced by

* [shipment_route_segment](/tables/shipment_route_segment.md) via `delivery_id`

# Examples

```sql
SELECT * FROM "public"."delivery" LIMIT 10;
```
