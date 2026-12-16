---
type: PostgreSQL Table
title: public.content_purpose_type
description: OFBiz content table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/content_purpose_type
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.content_purpose_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_purpose_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [content_purpose](/tables/content_purpose.md) via `content_purpose_type_id`
* [content_purpose_operation](/tables/content_purpose_operation.md) via `content_purpose_type_id`
* [data_resource_purpose](/tables/data_resource_purpose.md) via `content_purpose_type_id`

# Examples

```sql
SELECT * FROM "public"."content_purpose_type" LIMIT 10;
```
