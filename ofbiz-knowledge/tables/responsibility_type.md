---
type: PostgreSQL Table
title: public.responsibility_type
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/responsibility_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.responsibility_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `responsibility_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [responsibility_type](/tables/responsibility_type.md) (`responsibility_type_id`)

# Referenced by

* [empl_position_responsibility](/tables/empl_position_responsibility.md) via `responsibility_type_id`
* [responsibility_type](/tables/responsibility_type.md) via `parent_type_id`
* [valid_responsibility](/tables/valid_responsibility.md) via `responsibility_type_id`

# Examples

```sql
SELECT * FROM "public"."responsibility_type" LIMIT 10;
```
