---
type: PostgreSQL Table
title: public.invoice_item_type_map
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_item_type_map
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
row_estimate: 74
---

# public.invoice_item_type_map

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_item_map_key` | character varying(20) | no |  | PK |  |
| `invoice_type_id` | character varying(20) | no |  | PK |  |
| `invoice_item_type_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `invoice_type_id` references [invoice_type](/tables/invoice_type.md) (`invoice_type_id`)
* `invoice_item_type_id` references [invoice_item_type](/tables/invoice_item_type.md) (`invoice_item_type_id`)

# Examples

```sql
SELECT * FROM "public"."invoice_item_type_map" LIMIT 10;
```
