---
type: PostgreSQL Table
title: public.tarpitted_login_view
description: OFBiz security table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tarpitted_login_view
tags: [ofbiz, security]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: security
contains_pii: false
classified_by: rules
---

# public.tarpitted_login_view

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `view_name_id` | character varying(60) | no |  | PK |  |
| `user_login_id` | character varying(255) | no |  | PK |  |
| `tarpit_release_date_time` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."tarpitted_login_view" LIMIT 10;
```
