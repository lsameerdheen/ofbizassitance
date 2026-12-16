---
type: PostgreSQL Table
title: public.product_config
description: OFBiz product table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_config
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_config

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `config_item_id` | character varying(20) | no |  | PK |  |
| `sequence_num` | numeric(20,0) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `long_description` | text | yes |  |  |  |
| `config_type_id` | character varying(20) | yes |  |  |  |
| `default_config_option_id` | character varying(20) | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `is_mandatory` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `config_item_id` references [product_config_item](/tables/product_config_item.md) (`config_item_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Examples

```sql
SELECT * FROM "public"."product_config" LIMIT 10;
```
