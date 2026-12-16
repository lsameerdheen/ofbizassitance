---
type: PostgreSQL Table
title: public.meta_data_predicate
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/meta_data_predicate
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.meta_data_predicate

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `meta_data_predicate_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [content_meta_data](/tables/content_meta_data.md) via `meta_data_predicate_id`
* [data_resource_meta_data](/tables/data_resource_meta_data.md) via `meta_data_predicate_id`

# Examples

```sql
SELECT * FROM "public"."meta_data_predicate" LIMIT 10;
```
