---
type: PostgreSQL Table
title: public.order_adjustment_billing
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/order_adjustment_billing
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.order_adjustment_billing

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `order_adjustment_id` | character varying(20) | no |  | PK |  |
| `invoice_id` | character varying(20) | no |  | PK |  |
| `invoice_item_seq_id` | character varying(20) | no |  | PK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `invoice_id, invoice_item_seq_id` references [invoice_item](/tables/invoice_item.md) (`invoice_id, invoice_item_seq_id`)
* `order_adjustment_id` references [order_adjustment](/tables/order_adjustment.md) (`order_adjustment_id`)

# Examples

```sql
SELECT * FROM "public"."order_adjustment_billing" LIMIT 10;
```
