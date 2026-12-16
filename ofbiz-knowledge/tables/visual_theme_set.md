---
type: PostgreSQL Table
title: public.visual_theme_set
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/visual_theme_set
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.visual_theme_set

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `visual_theme_set_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [visual_theme](/tables/visual_theme.md) via `visual_theme_set_id`
* [web_site](/tables/web_site.md) via `visual_theme_set_id`

# Examples

```sql
SELECT * FROM "public"."visual_theme_set" LIMIT 10;
```
