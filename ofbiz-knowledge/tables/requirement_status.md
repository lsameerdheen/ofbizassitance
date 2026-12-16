---
type: PostgreSQL Table
title: public.requirement_status
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/requirement_status
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.requirement_status

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `requirement_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | no |  | PK |  |
| `status_date` | timestamp with time zone | yes |  |  |  |
| `change_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `requirement_id` references [requirement](/tables/requirement.md) (`requirement_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `change_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."requirement_status" LIMIT 10;
```
