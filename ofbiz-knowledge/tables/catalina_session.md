---
type: PostgreSQL Table
title: public.catalina_session
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/catalina_session
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.catalina_session

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `session_id` | character varying(60) | no |  | PK |  |
| `session_size` | numeric(20,0) | yes |  |  |  |
| `session_info` | bytea | yes |  |  |  |
| `is_valid` | character(1) | yes |  |  |  |
| `max_idle` | numeric(20,0) | yes |  |  |  |
| `last_accessed` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."catalina_session" LIMIT 10;
```
