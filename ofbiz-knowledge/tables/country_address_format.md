---
type: PostgreSQL Table
title: public.country_address_format
description: OFBiz other table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/country_address_format
tags: [ofbiz, other, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: true
classified_by: rules
---

# public.country_address_format

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `geo_id` | character varying(20) | no |  | PK |  |
| `geo_assoc_type_id` | character varying(20) | yes |  | FK |  |
| `require_state_province_id` | character varying(20) | yes |  |  |  |
| `require_postal_code` | character(1) | yes |  |  |  |
| `postal_code_regex` | character varying(255) | yes |  |  |  |
| `has_postal_code_ext` | character(1) | yes |  |  |  |
| `require_postal_code_ext` | character(1) | yes |  |  |  |
| `address_format` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `geo_assoc_type_id` references [geo_assoc_type](/tables/geo_assoc_type.md) (`geo_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."country_address_format" LIMIT 10;
```
