---
type: PostgreSQL Table
title: public.product_assoc
description: OFBiz product table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_assoc
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 59
---

# public.product_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `product_id_to` | character varying(20) | no |  | PK |  |
| `product_assoc_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `reason` | character varying(255) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `scrap_factor` | numeric(18,6) | yes |  |  |  |
| `instruction` | character varying(255) | yes |  |  |  |
| `routing_work_effort_id` | character varying(20) | yes |  | FK |  |
| `estimate_calc_method` | character varying(20) | yes |  | FK |  |
| `recurrence_info_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id_to` references [product](/tables/product.md) (`product_id`)
* `estimate_calc_method` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `recurrence_info_id` references [recurrence_info](/tables/recurrence_info.md) (`recurrence_info_id`)
* `routing_work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)
* `product_assoc_type_id` references [product_assoc_type](/tables/product_assoc_type.md) (`product_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_assoc" LIMIT 10;
```
