---
type: PostgreSQL Table
title: public.vendor_product
description: OFBiz product table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/vendor_product
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.vendor_product

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `vendor_party_id` | character varying(20) | no |  | PK |  |
| `product_store_group_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id` references [product](/tables/product.md) (`product_id`)
* `product_store_group_id` references [product_store_group](/tables/product_store_group.md) (`product_store_group_id`)
* `vendor_party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."vendor_product" LIMIT 10;
```
