---
type: PostgreSQL Table
title: public.tax_authority_rate_product
description: OFBiz accounting table with 20 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tax_authority_rate_product
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.tax_authority_rate_product

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `tax_authority_rate_seq_id` | character varying(20) | no |  | PK |  |
| `tax_auth_geo_id` | character varying(20) | yes |  | FK |  |
| `tax_auth_party_id` | character varying(20) | yes |  | FK |  |
| `tax_authority_rate_type_id` | character varying(20) | yes |  | FK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `product_category_id` | character varying(20) | yes |  | FK |  |
| `title_transfer_enum_id` | character varying(20) | yes |  |  |  |
| `min_item_price` | numeric(18,2) | yes |  |  |  |
| `min_purchase` | numeric(18,2) | yes |  |  |  |
| `tax_shipping` | character(1) | yes |  |  |  |
| `tax_percentage` | numeric(18,6) | yes |  |  |  |
| `tax_promotions` | character(1) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `is_tax_in_shipping_price` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `tax_authority_rate_type_id` references [tax_authority_rate_type](/tables/tax_authority_rate_type.md) (`tax_authority_rate_type_id`)
* `tax_auth_geo_id, tax_auth_party_id` references [tax_authority](/tables/tax_authority.md) (`tax_auth_geo_id, tax_auth_party_id`)

# Referenced by

* [invoice_item](/tables/invoice_item.md) via `tax_authority_rate_seq_id`
* [order_adjustment](/tables/order_adjustment.md) via `tax_authority_rate_seq_id`
* [return_adjustment](/tables/return_adjustment.md) via `tax_authority_rate_seq_id`

# Examples

```sql
SELECT * FROM "public"."tax_authority_rate_product" LIMIT 10;
```
