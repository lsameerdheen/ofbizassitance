---
type: PostgreSQL Table
title: public.product_promo_code_email
description: OFBiz product table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo_code_email
tags: [ofbiz, product, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: true
classified_by: rules
---

# public.product_promo_code_email

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_code_id` | character varying(20) | no |  | PK |  |
| `email_address` | character varying(320) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_promo_code_id` references [product_promo_code](/tables/product_promo_code.md) (`product_promo_code_id`)

# Examples

```sql
SELECT * FROM "public"."product_promo_code_email" LIMIT 10;
```
