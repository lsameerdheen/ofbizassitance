---
type: PostgreSQL Table
title: public.fixed_asset_type
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fixed_asset_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [fixed_asset_type](/tables/fixed_asset_type.md) (`fixed_asset_type_id`)

# Referenced by

* [fixed_asset](/tables/fixed_asset.md) via `fixed_asset_type_id`
* [fixed_asset_type](/tables/fixed_asset_type.md) via `parent_type_id`
* [fixed_asset_type_attr](/tables/fixed_asset_type_attr.md) via `fixed_asset_type_id`
* [work_effort_fixed_asset_std](/tables/work_effort_fixed_asset_std.md) via `fixed_asset_type_id`

# Examples

```sql
SELECT * FROM "public"."fixed_asset_type" LIMIT 10;
```
