---
type: PostgreSQL Table
title: public.invoice_item_assoc
description: OFBiz accounting table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_item_assoc
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.invoice_item_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_id_from` | character varying(20) | no |  | PK |  |
| `invoice_item_seq_id_from` | character varying(20) | no |  | PK |  |
| `invoice_id_to` | character varying(20) | no |  | PK |  |
| `invoice_item_seq_id_to` | character varying(20) | no |  | PK |  |
| `invoice_item_assoc_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `party_id_from` | character varying(20) | yes |  |  |  |
| `party_id_to` | character varying(20) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `invoice_id_from, invoice_item_seq_id_from` references [invoice_item](/tables/invoice_item.md) (`invoice_id, invoice_item_seq_id`)
* `invoice_id_to, invoice_item_seq_id_to` references [invoice_item](/tables/invoice_item.md) (`invoice_id, invoice_item_seq_id`)
* `invoice_item_assoc_type_id` references [invoice_item_assoc_type](/tables/invoice_item_assoc_type.md) (`invoice_item_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."invoice_item_assoc" LIMIT 10;
```
