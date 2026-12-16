---
type: PostgreSQL Table
title: public.protected_view
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/protected_view
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.protected_view

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `group_id` | character varying(20) | no |  | PK |  |
| `view_name_id` | character varying(60) | no |  | PK |  |
| `max_hits` | numeric(20,0) | yes |  |  |  |
| `max_hits_duration` | numeric(20,0) | yes |  |  |  |
| `tarpit_duration` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `group_id` references [security_group](/tables/security_group.md) (`group_id`)

# Examples

```sql
SELECT * FROM "public"."protected_view" LIMIT 10;
```
