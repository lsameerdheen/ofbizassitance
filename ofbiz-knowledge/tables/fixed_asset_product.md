---
type: PostgreSQL Table
title: public.fixed_asset_product
description: OFBiz accounting table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fixed_asset_product
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fixed_asset_product

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fixed_asset_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `fixed_asset_product_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `quantity_uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `fixed_asset_product_type_id` references [fixed_asset_product_type](/tables/fixed_asset_product_type.md) (`fixed_asset_product_type_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `quantity_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Examples

```sql
SELECT * FROM "public"."fixed_asset_product" LIMIT 10;
```
