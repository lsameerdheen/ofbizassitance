---
type: PostgreSQL Table
title: public.product_maint
description: OFBiz product table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_maint
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_maint

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `product_maint_seq_id` | character varying(20) | no |  | PK |  |
| `product_maint_type_id` | character varying(20) | yes |  | FK |  |
| `maint_name` | character varying(100) | yes |  |  |  |
| `maint_template_work_effort_id` | character varying(20) | yes |  | FK |  |
| `interval_quantity` | numeric(18,6) | yes |  |  |  |
| `interval_uom_id` | character varying(20) | yes |  | FK |  |
| `interval_meter_type_id` | character varying(20) | yes |  | FK |  |
| `repeat_count` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `interval_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `product_maint_type_id` references [product_maint_type](/tables/product_maint_type.md) (`product_maint_type_id`)
* `interval_meter_type_id` references [product_meter_type](/tables/product_meter_type.md) (`product_meter_type_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `maint_template_work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."product_maint" LIMIT 10;
```
