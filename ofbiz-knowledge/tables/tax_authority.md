---
type: PostgreSQL Table
title: public.tax_authority
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tax_authority
tags: [ofbiz, accounting, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: true
classified_by: rules
---

# public.tax_authority

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `tax_auth_geo_id` | character varying(20) | no |  | PK |  |
| `tax_auth_party_id` | character varying(20) | no |  | PK |  |
| `require_tax_id_for_exemption` | character(1) | yes |  |  |  |
| `tax_id_format_pattern` | character varying(255) | yes |  |  |  |
| `include_tax_in_price` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `tax_auth_geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `tax_auth_party_id` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [order_adjustment](/tables/order_adjustment.md) via `tax_auth_geo_id, tax_auth_party_id`
* [party_tax_auth_info](/tables/party_tax_auth_info.md) via `tax_auth_geo_id, tax_auth_party_id`
* [product_store](/tables/product_store.md) via `vat_tax_auth_geo_id, vat_tax_auth_party_id`
* [quote_adjustment](/tables/quote_adjustment.md) via `tax_auth_geo_id, tax_auth_party_id`
* [return_adjustment](/tables/return_adjustment.md) via `tax_auth_geo_id, tax_auth_party_id`
* [tax_authority_assoc](/tables/tax_authority_assoc.md) via `to_tax_auth_geo_id, to_tax_auth_party_id`
* [tax_authority_assoc](/tables/tax_authority_assoc.md) via `tax_auth_geo_id, tax_auth_party_id`
* [tax_authority_category](/tables/tax_authority_category.md) via `tax_auth_geo_id, tax_auth_party_id`
* [tax_authority_gl_account](/tables/tax_authority_gl_account.md) via `tax_auth_geo_id, tax_auth_party_id`
* [tax_authority_rate_product](/tables/tax_authority_rate_product.md) via `tax_auth_geo_id, tax_auth_party_id`

# Examples

```sql
SELECT * FROM "public"."tax_authority" LIMIT 10;
```
