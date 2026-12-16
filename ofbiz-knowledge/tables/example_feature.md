---
type: PostgreSQL Table
title: public.example_feature
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/example_feature
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.example_feature

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `example_feature_id` | character varying(20) | no |  | PK |  |
| `feature_source_enum_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `feature_source_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Referenced by

* [example_feature_appl](/tables/example_feature_appl.md) via `example_feature_id`

# Examples

```sql
SELECT * FROM "public"."example_feature" LIMIT 10;
```
