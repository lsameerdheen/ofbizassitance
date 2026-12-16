---
type: PostgreSQL Table
title: public.postal_address_boundary
description: OFBiz party table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/postal_address_boundary
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.postal_address_boundary

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `geo_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `geo_id` references [geo](/tables/geo.md) (`geo_id`)

# Examples

```sql
SELECT * FROM "public"."postal_address_boundary" LIMIT 10;
```
