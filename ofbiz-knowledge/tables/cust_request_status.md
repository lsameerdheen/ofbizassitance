---
type: PostgreSQL Table
title: public.cust_request_status
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cust_request_status
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cust_request_status

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_status_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `cust_request_id` | character varying(20) | yes |  | FK |  |
| `cust_request_item_seq_id` | character varying(20) | yes |  |  |  |
| `status_date` | timestamp with time zone | yes |  |  |  |
| `change_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cust_request_id` references [cust_request](/tables/cust_request.md) (`cust_request_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `change_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."cust_request_status" LIMIT 10;
```
