---
type: PostgreSQL Table
title: public.invoice_term
description: OFBiz accounting table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_term
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.invoice_term

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_term_id` | character varying(20) | no |  | PK |  |
| `term_type_id` | character varying(20) | yes |  | FK |  |
| `invoice_id` | character varying(20) | yes |  | FK |  |
| `invoice_item_seq_id` | character varying(20) | yes |  |  |  |
| `term_value` | numeric(18,2) | yes |  |  |  |
| `term_days` | numeric(20,0) | yes |  |  |  |
| `text_value` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `invoice_id` references [invoice](/tables/invoice.md) (`invoice_id`)
* `term_type_id` references [term_type](/tables/term_type.md) (`term_type_id`)

# Referenced by

* [invoice_term_attribute](/tables/invoice_term_attribute.md) via `invoice_term_id`

# Examples

```sql
SELECT * FROM "public"."invoice_term" LIMIT 10;
```
