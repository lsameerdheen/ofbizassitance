---
type: PostgreSQL Table
title: public.data_resource_meta_data
description: OFBiz content table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/data_resource_meta_data
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.data_resource_meta_data

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `data_resource_id` | character varying(20) | no |  | PK |  |
| `meta_data_predicate_id` | character varying(20) | no |  | PK |  |
| `meta_data_value` | character varying(255) | yes |  |  |  |
| `data_source_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `data_resource_id` references [data_resource](/tables/data_resource.md) (`data_resource_id`)
* `meta_data_predicate_id` references [meta_data_predicate](/tables/meta_data_predicate.md) (`meta_data_predicate_id`)
* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)

# Examples

```sql
SELECT * FROM "public"."data_resource_meta_data" LIMIT 10;
```
