---
type: PostgreSQL Table
title: public.visual_theme
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/visual_theme
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.visual_theme

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `visual_theme_id` | character varying(20) | no |  | PK |  |
| `visual_theme_set_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `visual_theme_set_id` references [visual_theme_set](/tables/visual_theme_set.md) (`visual_theme_set_id`)

# Referenced by

* [visual_theme_resource](/tables/visual_theme_resource.md) via `visual_theme_id`

# Examples

```sql
SELECT * FROM "public"."visual_theme" LIMIT 10;
```
