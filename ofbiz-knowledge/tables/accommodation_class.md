---
type: PostgreSQL Table
title: public.accommodation_class
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/accommodation_class
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.accommodation_class

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `accommodation_class_id` | character varying(20) | no |  | PK |  |
| `parent_class_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_class_id` references [accommodation_class](/tables/accommodation_class.md) (`accommodation_class_id`)

# Referenced by

* [accommodation_class](/tables/accommodation_class.md) via `parent_class_id`
* [accommodation_map](/tables/accommodation_map.md) via `accommodation_class_id`
* [accommodation_spot](/tables/accommodation_spot.md) via `accommodation_class_id`

# Examples

```sql
SELECT * FROM "public"."accommodation_class" LIMIT 10;
```
