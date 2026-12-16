---
type: PostgreSQL Table
title: public.cust_request_item
description: OFBiz other table with 21 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/cust_request_item
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.cust_request_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `cust_request_id` | character varying(20) | no |  | PK |  |
| `cust_request_item_seq_id` | character varying(20) | no |  | PK |  |
| `cust_request_resolution_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `priority` | numeric(20,0) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `required_by_date` | timestamp with time zone | yes |  |  |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `selected_amount` | numeric(18,6) | yes |  |  |  |
| `maximum_amount` | numeric(18,2) | yes |  |  |  |
| `reserv_start` | timestamp with time zone | yes |  |  |  |
| `reserv_length` | numeric(18,6) | yes |  |  |  |
| `reserv_persons` | numeric(18,6) | yes |  |  |  |
| `config_id` | character varying(20) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `story` | text | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `cust_request_id` references [cust_request](/tables/cust_request.md) (`cust_request_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `cust_request_resolution_id` references [cust_request_resolution](/tables/cust_request_resolution.md) (`cust_request_resolution_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [cust_request_item_note](/tables/cust_request_item_note.md) via `cust_request_id, cust_request_item_seq_id`
* [cust_request_item_work_effort](/tables/cust_request_item_work_effort.md) via `cust_request_id, cust_request_item_seq_id`
* [quote_item](/tables/quote_item.md) via `cust_request_id, cust_request_item_seq_id`
* [requirement_cust_request](/tables/requirement_cust_request.md) via `cust_request_id, cust_request_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."cust_request_item" LIMIT 10;
```
