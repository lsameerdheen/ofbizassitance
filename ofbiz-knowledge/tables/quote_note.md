---
type: PostgreSQL Table
title: public.quote_note
description: OFBiz order table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote_note
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote_note

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `quote_id` | character varying(20) | no |  | PK |  |
| `note_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `note_id` references [note_data](/tables/note_data.md) (`note_id`)
* `quote_id` references [quote](/tables/quote.md) (`quote_id`)

# Examples

```sql
SELECT * FROM "public"."quote_note" LIMIT 10;
```
