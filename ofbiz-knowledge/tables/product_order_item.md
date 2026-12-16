---
type: PostgreSQL Table
title: public.product_order_item
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_order_item
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_order_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `order_item_seq_id` | character varying(20) | no |  | PK |  |
| `engagement_id` | character varying(20) | no |  | PK |  |
| `engagement_item_seq_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `engagement_id` references [order_header](/tables/order_header.md) (`order_id`)
* `engagement_id, engagement_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Examples

```sql
SELECT * FROM "public"."product_order_item" LIMIT 10;
```
