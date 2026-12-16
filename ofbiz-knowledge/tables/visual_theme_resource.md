---
type: PostgreSQL Table
title: public.visual_theme_resource
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/visual_theme_resource
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.visual_theme_resource

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `visual_theme_id` | character varying(20) | no |  | PK |  |
| `resource_type_enum_id` | character varying(20) | no |  | PK |  |
| `sequence_id` | character varying(20) | no |  | PK |  |
| `resource_value` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `visual_theme_id` references [visual_theme](/tables/visual_theme.md) (`visual_theme_id`)
* `resource_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Examples

```sql
SELECT * FROM "public"."visual_theme_resource" LIMIT 10;
```
