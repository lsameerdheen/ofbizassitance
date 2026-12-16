---
type: PostgreSQL Table
title: public.geo
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/geo
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 1343
---

# public.geo

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `geo_id` | character varying(20) | no |  | PK |  |
| `geo_type_id` | character varying(20) | yes |  | FK |  |
| `geo_name` | character varying(100) | yes |  |  |  |
| `geo_code` | character varying(60) | yes |  |  |  |
| `geo_sec_code` | character varying(60) | yes |  |  |  |
| `abbreviation` | character varying(60) | yes |  |  |  |
| `well_known_text` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `geo_type_id` references [geo_type](/tables/geo_type.md) (`geo_type_id`)

# Referenced by

* [agreement_geographical_applic](/tables/agreement_geographical_applic.md) via `geo_id`
* [cost_component](/tables/cost_component.md) via `geo_id`
* [country_address_format](/tables/country_address_format.md) via `geo_id`
* [geo_assoc](/tables/geo_assoc.md) via `geo_id_to`
* [geo_assoc](/tables/geo_assoc.md) via `geo_id`
* [invoice_item](/tables/invoice_item.md) via `tax_auth_geo_id`
* [order_adjustment](/tables/order_adjustment.md) via `primary_geo_id`
* [order_adjustment](/tables/order_adjustment.md) via `secondary_geo_id`
* [payment_application](/tables/payment_application.md) via `tax_auth_geo_id`
* [postal_address](/tables/postal_address.md) via `country_geo_id`
* [postal_address](/tables/postal_address.md) via `city_geo_id`
* [postal_address](/tables/postal_address.md) via `county_geo_id`
* [postal_address](/tables/postal_address.md) via `municipality_geo_id`
* [postal_address](/tables/postal_address.md) via `postal_code_geo_id`
* [postal_address](/tables/postal_address.md) via `state_province_geo_id`
* [postal_address_boundary](/tables/postal_address_boundary.md) via `geo_id`
* [product](/tables/product.md) via `origin_geo_id`
* [product_geo](/tables/product_geo.md) via `geo_id`
* [product_price](/tables/product_price.md) via `tax_auth_geo_id`
* [quote_adjustment](/tables/quote_adjustment.md) via `primary_geo_id`
* [quote_adjustment](/tables/quote_adjustment.md) via `secondary_geo_id`
* [reorder_guideline](/tables/reorder_guideline.md) via `geo_id`
* [return_adjustment](/tables/return_adjustment.md) via `primary_geo_id`
* [return_adjustment](/tables/return_adjustment.md) via `secondary_geo_id`
* [segment_group_geo](/tables/segment_group_geo.md) via `geo_id`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `geo_id_from`
* [shipment_cost_estimate](/tables/shipment_cost_estimate.md) via `geo_id_to`
* [shipment_time_estimate](/tables/shipment_time_estimate.md) via `geo_id_from`
* [shipment_time_estimate](/tables/shipment_time_estimate.md) via `geo_id_to`
* [survey_question](/tables/survey_question.md) via `geo_id`
* [tax_authority](/tables/tax_authority.md) via `tax_auth_geo_id`

# Examples

```sql
SELECT * FROM "public"."geo" LIMIT 10;
```
