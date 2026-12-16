---
type: PostgreSQL Table
title: public.requirement_type
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/requirement_type
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.requirement_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `requirement_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [requirement_type](/tables/requirement_type.md) (`requirement_type_id`)

# Referenced by

* [requirement](/tables/requirement.md) via `requirement_type_id`
* [requirement_type](/tables/requirement_type.md) via `parent_type_id`
* [requirement_type_attr](/tables/requirement_type_attr.md) via `requirement_type_id`

# Examples

```sql
SELECT * FROM "public"."requirement_type" LIMIT 10;
```
