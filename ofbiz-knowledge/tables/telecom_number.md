---
type: PostgreSQL Table
title: public.telecom_number
description: OFBiz party table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/telecom_number
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.telecom_number

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `country_code` | character varying(10) | yes |  |  |  |
| `area_code` | character varying(10) | yes |  |  |  |
| `contact_number` | character varying(60) | yes |  |  |  |
| `ask_for_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)

# Referenced by

* [order_item_ship_group](/tables/order_item_ship_group.md) via `telecom_contact_mech_id`
* [shipment](/tables/shipment.md) via `destination_telecom_number_id`
* [shipment](/tables/shipment.md) via `origin_telecom_number_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `dest_telecom_number_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `origin_telecom_number_id`

# Examples

```sql
SELECT * FROM "public"."telecom_number" LIMIT 10;
```
