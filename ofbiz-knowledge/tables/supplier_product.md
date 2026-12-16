---
type: PostgreSQL Table
title: public.supplier_product
description: OFBiz product table with 24 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/supplier_product
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 99
---

# public.supplier_product

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `available_from_date` | timestamp with time zone | no |  | PK |  |
| `available_thru_date` | timestamp with time zone | yes |  |  |  |
| `supplier_pref_order_id` | character varying(20) | yes |  | FK |  |
| `supplier_rating_type_id` | character varying(20) | yes |  | FK |  |
| `standard_lead_time_days` | numeric(18,6) | yes |  |  |  |
| `minimum_order_quantity` | numeric(18,6) | no |  | PK |  |
| `order_qty_increments` | numeric(18,6) | yes |  |  |  |
| `units_included` | numeric(18,6) | yes |  |  |  |
| `quantity_uom_id` | character varying(20) | yes |  | FK |  |
| `agreement_id` | character varying(20) | yes |  | FK |  |
| `agreement_item_seq_id` | character varying(20) | yes |  | FK |  |
| `last_price` | numeric(18,3) | yes |  |  |  |
| `shipping_price` | numeric(18,3) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | no |  | PK |  |
| `supplier_product_name` | character varying(100) | yes |  |  |  |
| `supplier_product_id` | character varying(60) | yes |  |  |  |
| `can_drop_ship` | character(1) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `agreement_id, agreement_item_seq_id` references [agreement_item](/tables/agreement_item.md) (`agreement_id, agreement_item_seq_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `quantity_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `supplier_pref_order_id` references [supplier_pref_order](/tables/supplier_pref_order.md) (`supplier_pref_order_id`)
* `supplier_rating_type_id` references [supplier_rating_type](/tables/supplier_rating_type.md) (`supplier_rating_type_id`)

# Examples

```sql
SELECT * FROM "public"."supplier_product" LIMIT 10;
```
