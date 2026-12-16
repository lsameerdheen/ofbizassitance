---
type: PostgreSQL Table
title: public.web_site_publish_point
description: OFBiz content table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/web_site_publish_point
tags: [ofbiz, content]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: content
contains_pii: false
classified_by: rules
---

# public.web_site_publish_point

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `content_id` | character varying(20) | no |  | PK |  |
| `template_title` | character varying(255) | yes |  |  |  |
| `style_sheet_file` | character varying(255) | yes |  |  |  |
| `logo` | character varying(255) | yes |  |  |  |
| `medallion_logo` | character varying(255) | yes |  |  |  |
| `line_logo` | character varying(255) | yes |  |  |  |
| `left_bar_id` | character varying(20) | yes |  |  |  |
| `right_bar_id` | character varying(20) | yes |  |  |  |
| `content_dept` | character varying(20) | yes |  |  |  |
| `about_content_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)

# Examples

```sql
SELECT * FROM "public"."web_site_publish_point" LIMIT 10;
```
