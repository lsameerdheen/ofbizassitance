---
type: PostgreSQL Table
title: public.product_promo_action
description: OFBiz product table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_promo_action
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_promo_action

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_id` | character varying(20) | no |  | PK |  |
| `product_promo_rule_id` | character varying(20) | no |  | PK |  |
| `product_promo_action_seq_id` | character varying(20) | no |  | PK |  |
| `product_promo_action_enum_id` | character varying(20) | yes |  | FK |  |
| `custom_method_id` | character varying(20) | yes |  | FK |  |
| `order_adjustment_type_id` | character varying(20) | yes |  | FK |  |
| `service_name` | character varying(255) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `amount` | numeric(18,6) | yes |  |  |  |
| `product_id` | character varying(20) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  |  |  |
| `use_cart_quantity` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `product_promo_action_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `order_adjustment_type_id` references [order_adjustment_type](/tables/order_adjustment_type.md) (`order_adjustment_type_id`)
* `product_promo_id` references [product_promo](/tables/product_promo.md) (`product_promo_id`)
* `product_promo_id, product_promo_rule_id` references [product_promo_rule](/tables/product_promo_rule.md) (`product_promo_id, product_promo_rule_id`)

# Examples

```sql
SELECT * FROM "public"."product_promo_action" LIMIT 10;
```
