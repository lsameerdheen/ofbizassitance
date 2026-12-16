---
type: PostgreSQL Table
title: public.product_subscription_resource
description: OFBiz product table with 23 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_subscription_resource
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_subscription_resource

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `subscription_resource_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `purchase_from_date` | timestamp with time zone | yes |  |  |  |
| `purchase_thru_date` | timestamp with time zone | yes |  |  |  |
| `max_life_time` | numeric(20,0) | yes |  |  |  |
| `max_life_time_uom_id` | character varying(20) | yes |  | FK |  |
| `available_time` | numeric(20,0) | yes |  |  |  |
| `available_time_uom_id` | character varying(20) | yes |  | FK |  |
| `use_count_limit` | numeric(20,0) | yes |  |  |  |
| `use_time` | numeric(20,0) | yes |  |  |  |
| `use_time_uom_id` | character varying(20) | yes |  | FK |  |
| `use_role_type_id` | character varying(20) | yes |  | FK |  |
| `automatic_extend` | character(1) | yes |  |  |  |
| `cancl_autm_ext_time` | numeric(20,0) | yes |  |  |  |
| `cancl_autm_ext_time_uom_id` | character varying(20) | yes |  | FK |  |
| `grace_period_on_expiry` | numeric(20,0) | yes |  |  |  |
| `grace_period_on_expiry_uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `available_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `cancl_autm_ext_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `grace_period_on_expiry_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `max_life_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `subscription_resource_id` references [subscription_resource](/tables/subscription_resource.md) (`subscription_resource_id`)
* `use_role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `use_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Examples

```sql
SELECT * FROM "public"."product_subscription_resource" LIMIT 10;
```
