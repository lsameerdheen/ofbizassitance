---
type: PostgreSQL Table
title: public.product_promo_use
description: OFBiz product table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo_use
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_promo_use

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `promo_sequence_id` | character varying(20) | no |  | PK |  |
| `product_promo_id` | character varying(20) | yes |  | FK |  |
| `product_promo_code_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `total_discount_amount` | numeric(18,2) | yes |  |  |  |
| `quantity_left_in_actions` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_promo_code_id` references [product_promo_code](/tables/product_promo_code.md) (`product_promo_code_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `product_promo_id` references [product_promo](/tables/product_promo.md) (`product_promo_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."product_promo_use" LIMIT 10;
```
