---
type: PostgreSQL Table
title: public.fixed_asset_dep_method
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset_dep_method
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset_dep_method

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `depreciation_custom_method_id` | character varying(20) | no |  | PK |  |
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `depreciation_custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)

# Examples

```sql
SELECT * FROM "public"."fixed_asset_dep_method" LIMIT 10;
```
