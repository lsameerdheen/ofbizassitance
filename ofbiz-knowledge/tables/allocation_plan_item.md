---
type: PostgreSQL Table
title: public.allocation_plan_item
description: OFBiz other table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/allocation_plan_item
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.allocation_plan_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `plan_id` | character varying(20) | no |  | PK |  |
| `plan_item_seq_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `plan_method_enum_id` | character varying(20) | yes |  | FK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `allocated_quantity` | numeric(18,6) | yes |  |  |  |
| `priority_seq_id` | character varying(20) | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `plan_method_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `plan_id, product_id` references [allocation_plan_header](/tables/allocation_plan_header.md) (`plan_id, product_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Examples

```sql
SELECT * FROM "public"."allocation_plan_item" LIMIT 10;
```
