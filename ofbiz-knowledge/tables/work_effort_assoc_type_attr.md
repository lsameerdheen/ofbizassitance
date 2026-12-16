---
type: PostgreSQL Table
title: public.work_effort_assoc_type_attr
description: OFBiz workeffort table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_assoc_type_attr
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_assoc_type_attr

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_assoc_type_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `work_effort_assoc_type_id` references [work_effort_assoc_type](/tables/work_effort_assoc_type.md) (`work_effort_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_assoc_type_attr" LIMIT 10;
```
