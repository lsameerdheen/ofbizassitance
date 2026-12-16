---
type: PostgreSQL Table
title: public.mime_type
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/mime_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 69
---

# public.mime_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `mime_type_id` | character varying(255) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [communication_event](/tables/communication_event.md) via `content_mime_type_id`
* [file_extension](/tables/file_extension.md) via `mime_type_id`
* [mime_type_html_template](/tables/mime_type_html_template.md) via `mime_type_id`

# Examples

```sql
SELECT * FROM "public"."mime_type" LIMIT 10;
```
