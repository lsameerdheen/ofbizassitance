---
type: PostgreSQL Table
title: public.geo_assoc
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/geo_assoc
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 1252
---

# public.geo_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `geo_id` | character varying(20) | no |  | PK |  |
| `geo_id_to` | character varying(20) | no |  | PK |  |
| `geo_assoc_type_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `geo_id_to` references [geo](/tables/geo.md) (`geo_id`)
* `geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `geo_assoc_type_id` references [geo_assoc_type](/tables/geo_assoc_type.md) (`geo_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."geo_assoc" LIMIT 10;
```
