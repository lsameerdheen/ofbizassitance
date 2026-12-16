---
type: PostgreSQL Table
title: public.employment_app_source_type
description: OFBiz humanres table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/employment_app_source_type
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.employment_app_source_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `employment_app_source_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [employment_app_source_type](/tables/employment_app_source_type.md) (`employment_app_source_type_id`)

# Referenced by

* [employment_app_source_type](/tables/employment_app_source_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."employment_app_source_type" LIMIT 10;
```
