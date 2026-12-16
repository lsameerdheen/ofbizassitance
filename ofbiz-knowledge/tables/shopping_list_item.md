---
type: PostgreSQL Table
title: public.shopping_list_item
description: OFBiz order table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shopping_list_item
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.shopping_list_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shopping_list_id` | character varying(20) | no |  | PK |  |
| `shopping_list_item_seq_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `modified_price` | numeric(18,3) | yes |  |  |  |
| `reserv_start` | timestamp with time zone | yes |  |  |  |
| `reserv_length` | numeric(18,6) | yes |  |  |  |
| `reserv_persons` | numeric(18,6) | yes |  |  |  |
| `quantity_purchased` | numeric(18,6) | yes |  |  |  |
| `config_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shopping_list_id` references [shopping_list](/tables/shopping_list.md) (`shopping_list_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Referenced by

* [shopping_list_item_attribute](/tables/shopping_list_item_attribute.md) via `shopping_list_id, shopping_list_item_seq_id`
* [shopping_list_item_survey](/tables/shopping_list_item_survey.md) via `shopping_list_id, shopping_list_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."shopping_list_item" LIMIT 10;
```
