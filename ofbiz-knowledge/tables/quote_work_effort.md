---
type: PostgreSQL Table
title: public.quote_work_effort
description: OFBiz order table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote_work_effort
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote_work_effort

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `quote_id` | character varying(20) | no |  | PK |  |
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `quote_id` references [quote](/tables/quote.md) (`quote_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."quote_work_effort" LIMIT 10;
```
