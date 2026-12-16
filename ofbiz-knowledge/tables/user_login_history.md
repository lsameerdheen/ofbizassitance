---
type: PostgreSQL Table
title: public.user_login_history
description: OFBiz security table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/user_login_history
tags: [ofbiz, security, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: security
contains_pii: true
classified_by: rules
---

# public.user_login_history

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `user_login_id` | character varying(255) | no |  | PK |  |
| `visit_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `password_used` | character varying(255) | yes |  |  |  |
| `successful_login` | character(1) | yes |  |  |  |
| `origin_user_login_id` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."user_login_history" LIMIT 10;
```
