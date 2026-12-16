---
type: PostgreSQL Table
title: public.prod_conf_item_content_type
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/prod_conf_item_content_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.prod_conf_item_content_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `conf_item_content_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [prod_conf_item_content_type](/tables/prod_conf_item_content_type.md) (`conf_item_content_type_id`)

# Referenced by

* [prod_conf_item_content](/tables/prod_conf_item_content.md) via `conf_item_content_type_id`
* [prod_conf_item_content_type](/tables/prod_conf_item_content_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."prod_conf_item_content_type" LIMIT 10;
```
