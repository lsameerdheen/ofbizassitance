---
type: PostgreSQL Table
title: public.work_effort_fixed_asset_std
description: OFBiz workeffort table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_fixed_asset_std
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_fixed_asset_std

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `fixed_asset_type_id` | character varying(20) | no |  | PK |  |
| `estimated_quantity` | double precision | yes |  |  |  |
| `estimated_duration` | double precision | yes |  |  |  |
| `estimated_cost` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_type_id` references [fixed_asset_type](/tables/fixed_asset_type.md) (`fixed_asset_type_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_fixed_asset_std" LIMIT 10;
```
