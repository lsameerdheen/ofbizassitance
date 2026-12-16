---
type: PostgreSQL Table
title: public.order_requirement_commitment
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_requirement_commitment
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_requirement_commitment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_id` | character varying(20) | no |  | PK |  |
| `order_item_seq_id` | character varying(20) | no |  | PK |  |
| `requirement_id` | character varying(20) | no |  | PK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `order_id` references [order_header](/tables/order_header.md) (`order_id`)
* `requirement_id` references [requirement](/tables/requirement.md) (`requirement_id`)

# Examples

```sql
SELECT * FROM "public"."order_requirement_commitment" LIMIT 10;
```
