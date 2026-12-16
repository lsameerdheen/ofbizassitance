---
type: PostgreSQL Table
title: public.postal_address
description: OFBiz party table with 22 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/postal_address
tags: [ofbiz, party, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: true
classified_by: rules
---

# public.postal_address

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `to_name` | character varying(100) | yes |  |  |  |
| `attn_name` | character varying(100) | yes |  |  |  |
| `address1` | character varying(255) | yes |  |  |  |
| `address2` | character varying(255) | yes |  |  |  |
| `house_number` | numeric(20,0) | yes |  |  |  |
| `house_number_ext` | character varying(60) | yes |  |  |  |
| `directions` | character varying(255) | yes |  |  |  |
| `city` | character varying(100) | yes |  |  |  |
| `city_geo_id` | character varying(20) | yes |  | FK |  |
| `postal_code` | character varying(60) | yes |  |  |  |
| `postal_code_ext` | character varying(60) | yes |  |  |  |
| `country_geo_id` | character varying(20) | yes |  | FK |  |
| `state_province_geo_id` | character varying(20) | yes |  | FK |  |
| `county_geo_id` | character varying(20) | yes |  | FK |  |
| `municipality_geo_id` | character varying(20) | yes |  | FK |  |
| `postal_code_geo_id` | character varying(20) | yes |  | FK |  |
| `geo_point_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `country_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `city_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `county_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `geo_point_id` references [geo_point](/tables/geo_point.md) (`geo_point_id`)
* `municipality_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `postal_code_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `state_province_geo_id` references [geo](/tables/geo.md) (`geo_id`)

# Referenced by

* [billing_account](/tables/billing_account.md) via `contact_mech_id`
* [check_account](/tables/check_account.md) via `contact_mech_id`
* [credit_card](/tables/credit_card.md) via `contact_mech_id`
* [eft_account](/tables/eft_account.md) via `contact_mech_id`
* [gift_card](/tables/gift_card.md) via `contact_mech_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `contact_mech_id`
* [pay_pal_payment_method](/tables/pay_pal_payment_method.md) via `contact_mech_id`
* [postal_address_boundary](/tables/postal_address_boundary.md) via `contact_mech_id`
* [shipment](/tables/shipment.md) via `destination_contact_mech_id`
* [shipment](/tables/shipment.md) via `origin_contact_mech_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `dest_contact_mech_id`
* [shipment_route_segment](/tables/shipment_route_segment.md) via `origin_contact_mech_id`

# Examples

```sql
SELECT * FROM "public"."postal_address" LIMIT 10;
```
