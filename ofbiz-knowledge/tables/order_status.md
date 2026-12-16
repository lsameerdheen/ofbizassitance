---
type: PostgreSQL Table
title: public.order_status
description: OFBiz order table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_status
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_status

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_status_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  |  |  |
| `order_payment_preference_id` | character varying(20) | yes |  |  |  |
| `status_datetime` | timestamp with time zone | yes |  |  |  |
| `status_user_login` | character varying(255) | yes |  | FK |  |
| `change_reason` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `status_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."order_status" LIMIT 10;
```
