---
type: PostgreSQL Table
title: public.data_source
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/data_source
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.data_source

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `data_source_id` | character varying(20) | no |  | PK |  |
| `data_source_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `data_source_type_id` references [data_source_type](/tables/data_source_type.md) (`data_source_type_id`)

# Referenced by

* [content](/tables/content.md) via `data_source_id`
* [content_assoc](/tables/content_assoc.md) via `data_source_id`
* [content_meta_data](/tables/content_meta_data.md) via `data_source_id`
* [data_resource](/tables/data_resource.md) via `data_source_id`
* [data_resource_meta_data](/tables/data_resource_meta_data.md) via `data_source_id`
* [geo_point](/tables/geo_point.md) via `data_source_id`
* [party](/tables/party.md) via `data_source_id`
* [party_data_source](/tables/party_data_source.md) via `data_source_id`
* [sales_opportunity](/tables/sales_opportunity.md) via `data_source_id`

# Examples

```sql
SELECT * FROM "public"."data_source" LIMIT 10;
```
