---
type: PostgreSQL Table
title: public.cart_abandoned_line
description: OFBiz order table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cart_abandoned_line
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.cart_abandoned_line

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `visit_id` | character varying(20) | no |  | PK |  |
| `cart_abandoned_line_seq_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `prod_catalog_id` | character varying(20) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `reserv_start` | timestamp with time zone | yes |  |  |  |
| `reserv_length` | numeric(18,6) | yes |  |  |  |
| `reserv_persons` | numeric(18,6) | yes |  |  |  |
| `unit_price` | numeric(18,2) | yes |  |  |  |
| `reserv2nd_p_p_perc` | numeric(18,6) | yes |  |  |  |
| `reserv_nth_p_p_perc` | numeric(18,6) | yes |  |  |  |
| `config_id` | character varying(20) | yes |  |  |  |
| `total_with_adjustments` | numeric(18,2) | yes |  |  |  |
| `was_reserved` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id` references [product](/tables/product.md) (`product_id`)
* `prod_catalog_id` references [prod_catalog](/tables/prod_catalog.md) (`prod_catalog_id`)

# Examples

```sql
SELECT * FROM "public"."cart_abandoned_line" LIMIT 10;
```
