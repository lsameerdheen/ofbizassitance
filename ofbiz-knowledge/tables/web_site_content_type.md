---
type: PostgreSQL Table
title: public.web_site_content_type
description: OFBiz content table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/web_site_content_type
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.web_site_content_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `web_site_content_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [web_site_content_type](/tables/web_site_content_type.md) (`web_site_content_type_id`)

# Referenced by

* [web_site_content](/tables/web_site_content.md) via `web_site_content_type_id`
* [web_site_content_type](/tables/web_site_content_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."web_site_content_type" LIMIT 10;
```
