---
type: PostgreSQL Table
title: public.sales_forecast_detail
description: OFBiz other table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/sales_forecast_detail
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.sales_forecast_detail

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `sales_forecast_id` | character varying(20) | no |  | PK |  |
| `sales_forecast_detail_id` | character varying(20) | no |  | PK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `quantity_uom_id` | character varying(20) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `product_category_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `quantity_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `sales_forecast_id` references [sales_forecast](/tables/sales_forecast.md) (`sales_forecast_id`)

# Examples

```sql
SELECT * FROM "public"."sales_forecast_detail" LIMIT 10;
```
