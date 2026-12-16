---
type: PostgreSQL Table
title: public.product_config_stats
description: OFBiz product table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_config_stats
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_config_stats

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `config_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `num_of_confs` | numeric(20,0) | yes |  |  |  |
| `config_type_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id` references [product](/tables/product.md) (`product_id`)

# Examples

```sql
SELECT * FROM "public"."product_config_stats" LIMIT 10;
```
