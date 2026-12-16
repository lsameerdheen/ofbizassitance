---
type: PostgreSQL Table
title: public.work_effort_attribute
description: OFBiz workeffort table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_attribute
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_attribute

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `attr_name` | character varying(60) | no |  | PK |  |
| `attr_value` | character varying(255) | yes |  |  |  |
| `attr_description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_attribute" LIMIT 10;
```
