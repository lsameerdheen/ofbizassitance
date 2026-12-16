---
type: PostgreSQL Table
title: public.product_price_purpose
description: OFBiz product table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_price_purpose
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_price_purpose

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_price_purpose_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [order_payment_preference](/tables/order_payment_preference.md) via `product_price_purpose_id`
* [product_payment_method_type](/tables/product_payment_method_type.md) via `product_price_purpose_id`
* [product_price](/tables/product_price.md) via `product_price_purpose_id`

# Examples

```sql
SELECT * FROM "public"."product_price_purpose" LIMIT 10;
```
