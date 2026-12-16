---
type: PostgreSQL Table
title: public.work_requirement_fulfillment
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_requirement_fulfillment
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.work_requirement_fulfillment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `requirement_id` | character varying(20) | no |  | PK |  |
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `work_req_fulf_type_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `requirement_id` references [requirement](/tables/requirement.md) (`requirement_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `work_req_fulf_type_id` references [work_req_fulf_type](/tables/work_req_fulf_type.md) (`work_req_fulf_type_id`)

# Examples

```sql
SELECT * FROM "public"."work_requirement_fulfillment" LIMIT 10;
```
