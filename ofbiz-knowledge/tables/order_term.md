---
type: PostgreSQL Table
title: public.order_term
description: OFBiz order table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_term
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_term

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `term_type_id` | character varying(20) | no |  | PK |  |
| `order_id` | character varying(20) | no |  | PK |  |
| `order_item_seq_id` | character varying(20) | no |  | PK |  |
| `term_value` | numeric(18,2) | yes |  |  |  |
| `term_days` | numeric(20,0) | yes |  |  |  |
| `text_value` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `term_type_id` references [term_type](/tables/term_type.md) (`term_type_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [order_term_attribute](/tables/order_term_attribute.md) via `term_type_id, order_id, order_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."order_term" LIMIT 10;
```
