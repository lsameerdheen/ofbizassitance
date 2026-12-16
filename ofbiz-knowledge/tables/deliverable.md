---
type: PostgreSQL Table
title: public.deliverable
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/deliverable
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.deliverable

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `deliverable_id` | character varying(20) | no |  | PK |  |
| `deliverable_type_id` | character varying(20) | yes |  | FK |  |
| `deliverable_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `deliverable_type_id` references [deliverable_type](/tables/deliverable_type.md) (`deliverable_type_id`)

# Referenced by

* [requirement](/tables/requirement.md) via `deliverable_id`
* [work_effort_deliverable_prod](/tables/work_effort_deliverable_prod.md) via `deliverable_id`

# Examples

```sql
SELECT * FROM "public"."deliverable" LIMIT 10;
```
