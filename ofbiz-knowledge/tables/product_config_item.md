---
type: PostgreSQL Table
title: public.product_config_item
description: OFBiz product table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_config_item
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_config_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `config_item_id` | character varying(20) | no |  | PK |  |
| `config_item_type_id` | character varying(20) | yes |  |  |  |
| `config_item_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `long_description` | text | yes |  |  |  |
| `image_url` | character varying(2000) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [prod_conf_item_content](/tables/prod_conf_item_content.md) via `config_item_id`
* [product_config](/tables/product_config.md) via `config_item_id`
* [product_config_config](/tables/product_config_config.md) via `config_item_id`
* [product_config_option](/tables/product_config_option.md) via `config_item_id`
* [product_config_option_iactn](/tables/product_config_option_iactn.md) via `config_item_id`
* [product_config_option_iactn](/tables/product_config_option_iactn.md) via `config_item_id_to`
* [product_config_product](/tables/product_config_product.md) via `config_item_id`

# Examples

```sql
SELECT * FROM "public"."product_config_item" LIMIT 10;
```
