---
type: PostgreSQL Table
title: public.order_notification
description: OFBiz order table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_notification
tags: [ofbiz, order, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: true
classified_by: rules
---

# public.order_notification

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_notification_id` | character varying(20) | no |  | PK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `email_type` | character varying(20) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `notification_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `email_type` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)

# Examples

```sql
SELECT * FROM "public"."order_notification" LIMIT 10;
```
