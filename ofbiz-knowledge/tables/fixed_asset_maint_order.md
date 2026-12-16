---
type: PostgreSQL Table
title: public.fixed_asset_maint_order
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset_maint_order
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset_maint_order

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `maint_hist_seq_id` | character varying(20) | no |  | PK |  |
| `order_id` | character varying(20) | no |  | PK |  |
| `order_item_seq_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)

# Examples

```sql
SELECT * FROM "public"."fixed_asset_maint_order" LIMIT 10;
```
