---
type: PostgreSQL Table
title: public.accommodation_spot
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/accommodation_spot
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.accommodation_spot

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `accommodation_spot_id` | character varying(20) | no |  | PK |  |
| `accommodation_class_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `number_of_spaces` | numeric(20,0) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `accommodation_class_id` references [accommodation_class](/tables/accommodation_class.md) (`accommodation_class_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)

# Referenced by

* [work_effort](/tables/work_effort.md) via `accommodation_spot_id`

# Examples

```sql
SELECT * FROM "public"."accommodation_spot" LIMIT 10;
```
