---
type: PostgreSQL Table
title: public.data_resource_type
description: OFBiz content table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/data_resource_type
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.data_resource_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `data_resource_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [data_resource_type](/tables/data_resource_type.md) (`data_resource_type_id`)

# Referenced by

* [data_resource](/tables/data_resource.md) via `data_resource_type_id`
* [data_resource_type](/tables/data_resource_type.md) via `parent_type_id`
* [data_resource_type_attr](/tables/data_resource_type_attr.md) via `data_resource_type_id`

# Examples

```sql
SELECT * FROM "public"."data_resource_type" LIMIT 10;
```
