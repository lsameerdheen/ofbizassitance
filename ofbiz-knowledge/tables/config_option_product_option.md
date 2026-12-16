---
type: PostgreSQL Table
title: public.config_option_product_option
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/config_option_product_option
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.config_option_product_option

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `config_id` | character varying(20) | no |  | PK |  |
| `config_item_id` | character varying(20) | no |  | PK |  |
| `sequence_num` | numeric(20,0) | no |  | PK |  |
| `config_option_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `product_option_id` | character varying(20) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `config_id, config_item_id, config_option_id, sequence_num` references [product_config_config](/tables/product_config_config.md) (`config_id, config_item_id, config_option_id, sequence_num`)
* `config_item_id, config_option_id, product_id` references [product_config_product](/tables/product_config_product.md) (`config_item_id, config_option_id, product_id`)

# Examples

```sql
SELECT * FROM "public"."config_option_product_option" LIMIT 10;
```
