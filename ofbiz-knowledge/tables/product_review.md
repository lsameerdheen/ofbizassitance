---
type: PostgreSQL Table
title: public.product_review
description: OFBiz product table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_review
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_review

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_review_id` | character varying(20) | no |  | PK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `user_login_id` | character varying(255) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `posted_anonymous` | character(1) | yes |  |  |  |
| `posted_date_time` | timestamp with time zone | yes |  |  |  |
| `product_rating` | numeric(18,6) | yes |  |  |  |
| `product_review` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."product_review" LIMIT 10;
```
