---
type: PostgreSQL Table
title: public.skill_type
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/skill_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.skill_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `skill_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [skill_type](/tables/skill_type.md) (`skill_type_id`)

# Referenced by

* [job_requisition](/tables/job_requisition.md) via `skill_type_id`
* [party_skill](/tables/party_skill.md) via `skill_type_id`
* [quote_item](/tables/quote_item.md) via `skill_type_id`
* [skill_type](/tables/skill_type.md) via `parent_type_id`
* [work_effort_skill_standard](/tables/work_effort_skill_standard.md) via `skill_type_id`

# Examples

```sql
SELECT * FROM "public"."skill_type" LIMIT 10;
```
