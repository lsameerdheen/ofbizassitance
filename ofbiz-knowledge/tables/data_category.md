---
type: PostgreSQL Table
title: public.data_category
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/data_category
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.data_category

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `data_category_id` | character varying(20) | no |  | PK |  |
| `parent_category_id` | character varying(20) | yes |  | FK |  |
| `category_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_category_id` references [data_category](/tables/data_category.md) (`data_category_id`)

# Referenced by

* [data_category](/tables/data_category.md) via `parent_category_id`
* [data_resource](/tables/data_resource.md) via `data_category_id`

# Examples

```sql
SELECT * FROM "public"."data_category" LIMIT 10;
```
