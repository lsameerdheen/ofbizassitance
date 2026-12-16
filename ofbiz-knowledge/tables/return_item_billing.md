---
type: PostgreSQL Table
title: public.return_item_billing
description: OFBiz order table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/return_item_billing
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.return_item_billing

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `return_id` | character varying(20) | no |  | PK |  |
| `return_item_seq_id` | character varying(20) | no |  | PK |  |
| `invoice_id` | character varying(20) | no |  | PK |  |
| `invoice_item_seq_id` | character varying(20) | no |  | PK |  |
| `shipment_receipt_id` | character varying(20) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `invoice_id, invoice_item_seq_id` references [invoice_item](/tables/invoice_item.md) (`invoice_id, invoice_item_seq_id`)
* `shipment_receipt_id` references [shipment_receipt](/tables/shipment_receipt.md) (`receipt_id`)
* `return_id` references [return_header](/tables/return_header.md) (`return_id`)
* `return_id, return_item_seq_id` references [return_item](/tables/return_item.md) (`return_id, return_item_seq_id`)

# Examples

```sql
SELECT * FROM "public"."return_item_billing" LIMIT 10;
```
