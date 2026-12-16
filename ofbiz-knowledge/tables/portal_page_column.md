---
type: PostgreSQL Table
title: public.portal_page_column
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/portal_page_column
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.portal_page_column

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `portal_page_id` | character varying(20) | no |  | PK |  |
| `column_seq_id` | character varying(20) | no |  | PK |  |
| `column_width_pixels` | numeric(20,0) | yes |  |  |  |
| `column_width_percentage` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `portal_page_id` references [portal_page](/tables/portal_page.md) (`portal_page_id`)

# Examples

```sql
SELECT * FROM "public"."portal_page_column" LIMIT 10;
```
