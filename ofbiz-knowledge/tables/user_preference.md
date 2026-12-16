---
type: PostgreSQL Table
title: public.user_preference
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/user_preference
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.user_preference

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `user_login_id` | character varying(255) | no |  | PK |  |
| `user_pref_type_id` | character varying(60) | no |  | PK |  |
| `user_pref_group_type_id` | character varying(60) | yes |  | FK |  |
| `user_pref_value` | character varying(255) | yes |  |  |  |
| `user_pref_data_type` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `user_pref_group_type_id` references [user_pref_group_type](/tables/user_pref_group_type.md) (`user_pref_group_type_id`)

# Examples

```sql
SELECT * FROM "public"."user_preference" LIMIT 10;
```
