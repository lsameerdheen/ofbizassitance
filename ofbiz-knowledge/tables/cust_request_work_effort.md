---
type: PostgreSQL Table
title: public.cust_request_work_effort
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cust_request_work_effort
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cust_request_work_effort

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_id` | character varying(20) | no |  | PK |  |
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cust_request_id` references [cust_request](/tables/cust_request.md) (`cust_request_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."cust_request_work_effort" LIMIT 10;
```
