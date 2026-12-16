---
type: PostgreSQL Table
title: public.example_feature_appl_type
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/example_feature_appl_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.example_feature_appl_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `example_feature_appl_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [example_feature_appl_type](/tables/example_feature_appl_type.md) (`example_feature_appl_type_id`)

# Referenced by

* [example_feature_appl](/tables/example_feature_appl.md) via `example_feature_appl_type_id`
* [example_feature_appl_type](/tables/example_feature_appl_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."example_feature_appl_type" LIMIT 10;
```
