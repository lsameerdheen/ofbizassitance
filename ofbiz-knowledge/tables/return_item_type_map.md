---
type: PostgreSQL Table
title: public.return_item_type_map
description: OFBiz order table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/return_item_type_map
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.return_item_type_map

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `return_item_map_key` | character varying(20) | no |  | PK |  |
| `return_header_type_id` | character varying(20) | no |  | PK |  |
| `return_item_type_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `return_header_type_id` references [return_header_type](/tables/return_header_type.md) (`return_header_type_id`)

# Examples

```sql
SELECT * FROM "public"."return_item_type_map" LIMIT 10;
```
