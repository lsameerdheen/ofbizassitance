---
type: PostgreSQL Table
title: public.order_item_change
description: OFBiz order table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_item_change
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_item_change

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_item_change_id` | character varying(20) | no |  | PK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `change_type_enum_id` | character varying(20) | yes |  | FK |  |
| `change_datetime` | timestamp with time zone | yes |  |  |  |
| `change_user_login` | character varying(255) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `cancel_quantity` | numeric(18,6) | yes |  |  |  |
| `unit_price` | numeric(18,2) | yes |  |  |  |
| `item_description` | character varying(255) | yes |  |  |  |
| `reason_enum_id` | character varying(20) | yes |  | FK |  |
| `change_comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `reason_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `change_type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `change_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."order_item_change" LIMIT 10;
```
