---
type: PostgreSQL Table
title: public.product_config_product
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_config_product
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_config_product

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `config_item_id` | character varying(20) | no |  | PK |  |
| `config_option_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `config_item_id` references [product_config_item](/tables/product_config_item.md) (`config_item_id`)
* `config_item_id, config_option_id` references [product_config_option](/tables/product_config_option.md) (`config_item_id, config_option_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Referenced by

* [config_option_product_option](/tables/config_option_product_option.md) via `config_item_id, config_option_id, product_id`

# Examples

```sql
SELECT * FROM "public"."product_config_product" LIMIT 10;
```
