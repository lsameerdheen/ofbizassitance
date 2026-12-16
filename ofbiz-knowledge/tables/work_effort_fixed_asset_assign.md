---
type: PostgreSQL Table
title: public.work_effort_fixed_asset_assign
description: OFBiz workeffort table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_fixed_asset_assign
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_fixed_asset_assign

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `availability_status_id` | character varying(20) | yes |  | FK |  |
| `allocated_cost` | numeric(18,2) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `availability_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_fixed_asset_assign" LIMIT 10;
```
