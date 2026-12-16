---
type: PostgreSQL Table
title: public.allocation_plan_header
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/allocation_plan_header
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.allocation_plan_header

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `plan_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `plan_type_id` | character varying(20) | yes |  | FK |  |
| `plan_name` | character varying(100) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `plan_type_id` references [allocation_plan_type](/tables/allocation_plan_type.md) (`plan_type_id`)

# Referenced by

* [allocation_plan_item](/tables/allocation_plan_item.md) via `plan_id, product_id`

# Examples

```sql
SELECT * FROM "public"."allocation_plan_header" LIMIT 10;
```
