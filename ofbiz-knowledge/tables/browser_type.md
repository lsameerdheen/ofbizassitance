---
type: PostgreSQL Table
title: public.browser_type
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/browser_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.browser_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `browser_type_id` | character varying(20) | no |  | PK |  |
| `browser_name` | character varying(100) | yes |  |  |  |
| `browser_version` | character varying(10) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [user_agent](/tables/user_agent.md) via `browser_type_id`

# Examples

```sql
SELECT * FROM "public"."browser_type" LIMIT 10;
```
