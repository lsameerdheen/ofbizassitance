---
type: PostgreSQL Table
title: public.training_request
description: OFBiz other table with 5 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/training_request
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.training_request

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `training_request_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [person_training](/tables/person_training.md) via `training_request_id`

# Examples

```sql
SELECT * FROM "public"."training_request" LIMIT 10;
```
