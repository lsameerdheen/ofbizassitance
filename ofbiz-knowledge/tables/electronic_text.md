---
type: PostgreSQL Table
title: public.electronic_text
description: OFBiz content table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/electronic_text
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
row_estimate: 320
---

# public.electronic_text

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `data_resource_id` | character varying(20) | no |  | PK |  |
| `text_data` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `data_resource_id` references [data_resource](/tables/data_resource.md) (`data_resource_id`)

# Examples

```sql
SELECT * FROM "public"."electronic_text" LIMIT 10;
```
