---
type: PostgreSQL Table
title: public.web_page
description: OFBiz content table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/web_page
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.web_page

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `web_page_id` | character varying(20) | no |  | PK |  |
| `page_name` | character varying(100) | yes |  |  |  |
| `web_site_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `content_id` | character varying(20) | yes |  | FK |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `web_site_id` references [web_site](/tables/web_site.md) (`web_site_id`)

# Examples

```sql
SELECT * FROM "public"."web_page" LIMIT 10;
```
