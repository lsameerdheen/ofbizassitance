---
type: PostgreSQL Table
title: public.file_extension
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/file_extension
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.file_extension

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `file_extension_id` | character varying(60) | no |  | PK |  |
| `mime_type_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `mime_type_id` references [mime_type](/tables/mime_type.md) (`mime_type_id`)

# Examples

```sql
SELECT * FROM "public"."file_extension" LIMIT 10;
```
