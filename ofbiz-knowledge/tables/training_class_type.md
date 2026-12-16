---
type: PostgreSQL Table
title: public.training_class_type
description: OFBiz humanres table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/training_class_type
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.training_class_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `training_class_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [training_class_type](/tables/training_class_type.md) (`training_class_type_id`)

# Referenced by

* [person_training](/tables/person_training.md) via `training_class_type_id`
* [training_class_type](/tables/training_class_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."training_class_type" LIMIT 10;
```
