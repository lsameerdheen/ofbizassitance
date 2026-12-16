---
type: PostgreSQL Table
title: public.quote_item
description: OFBiz order table with 25 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote_item
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `quote_id` | character varying(20) | no |  | PK |  |
| `quote_item_seq_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `product_feature_id` | character varying(20) | yes |  | FK |  |
| `deliverable_type_id` | character varying(20) | yes |  | FK |  |
| `skill_type_id` | character varying(20) | yes |  | FK |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `work_effort_id` | character varying(20) | yes |  | FK |  |
| `cust_request_id` | character varying(20) | yes |  | FK |  |
| `cust_request_item_seq_id` | character varying(20) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `selected_amount` | numeric(18,6) | yes |  |  |  |
| `quote_unit_price` | numeric(18,2) | yes |  |  |  |
| `reserv_start` | timestamp with time zone | yes |  |  |  |
| `reserv_length` | numeric(18,6) | yes |  |  |  |
| `reserv_persons` | numeric(18,6) | yes |  |  |  |
| `config_id` | character varying(20) | yes |  |  |  |
| `estimated_delivery_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `is_promo` | character(1) | yes |  |  |  |
| `lead_time_days` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cust_request_id, cust_request_item_seq_id` references [cust_request_item](/tables/cust_request_item.md) (`cust_request_id, cust_request_item_seq_id`)
* `cust_request_id` references [cust_request](/tables/cust_request.md) (`cust_request_id`)
* `deliverable_type_id` references [deliverable_type](/tables/deliverable_type.md) (`deliverable_type_id`)
* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `quote_id` references [quote](/tables/quote.md) (`quote_id`)
* `skill_type_id` references [skill_type](/tables/skill_type.md) (`skill_type_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Referenced by

* [order_item](/tables/order_item.md) via `quote_id, quote_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."quote_item" LIMIT 10;
```
