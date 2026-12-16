---
type: PostgreSQL Table
title: public.custom_screen
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/custom_screen
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.custom_screen

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `custom_screen_id` | character varying(20) | no |  | PK |  |
| `custom_screen_type_id` | character varying(20) | yes |  | FK |  |
| `custom_screen_name` | character varying(255) | yes |  |  |  |
| `custom_screen_location` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `custom_screen_type_id` references [custom_screen_type](/tables/custom_screen_type.md) (`custom_screen_type_id`)

# Examples

```sql
SELECT * FROM "public"."custom_screen" LIMIT 10;
```
