---
type: PostgreSQL Table
title: public.work_effort_review
description: OFBiz workeffort table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_review
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_review

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `user_login_id` | character varying(255) | no |  | PK |  |
| `review_date` | timestamp with time zone | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `posted_anonymous` | character(1) | yes |  |  |  |
| `rating` | double precision | yes |  |  |  |
| `review_text` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_review" LIMIT 10;
```
