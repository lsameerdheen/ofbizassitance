---
type: PostgreSQL Table
title: public.product_content
description: OFBiz product table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_content
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 70
---

# public.product_content

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `content_id` | character varying(20) | no |  | PK |  |
| `product_content_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `purchase_from_date` | timestamp with time zone | yes |  |  |  |
| `purchase_thru_date` | timestamp with time zone | yes |  |  |  |
| `use_count_limit` | numeric(20,0) | yes |  |  |  |
| `use_time` | numeric(20,0) | yes |  |  |  |
| `use_time_uom_id` | character varying(20) | yes |  | FK |  |
| `use_role_type_id` | character varying(20) | yes |  | FK |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `content_id` references [content](/tables/content.md) (`content_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `product_content_type_id` references [product_content_type](/tables/product_content_type.md) (`product_content_type_id`)
* `use_role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `use_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Examples

```sql
SELECT * FROM "public"."product_content" LIMIT 10;
```
