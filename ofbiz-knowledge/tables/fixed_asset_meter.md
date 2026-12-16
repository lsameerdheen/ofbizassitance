---
type: PostgreSQL Table
title: public.fixed_asset_meter
description: OFBiz accounting table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset_meter
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset_meter

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `product_meter_type_id` | character varying(20) | no |  | PK |  |
| `reading_date` | timestamp with time zone | no |  | PK |  |
| `meter_value` | numeric(18,6) | yes |  |  |  |
| `reading_reason_enum_id` | character varying(20) | yes |  |  |  |
| `maint_hist_seq_id` | character varying(20) | yes |  | FK |  |
| `work_effort_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_id, maint_hist_seq_id` references [fixed_asset_maint](/tables/fixed_asset_maint.md) (`fixed_asset_id, maint_hist_seq_id`)
* `product_meter_type_id` references [product_meter_type](/tables/product_meter_type.md) (`product_meter_type_id`)

# Examples

```sql
SELECT * FROM "public"."fixed_asset_meter" LIMIT 10;
```
