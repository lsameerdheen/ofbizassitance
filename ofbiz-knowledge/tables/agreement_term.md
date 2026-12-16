---
type: PostgreSQL Table
title: public.agreement_term
description: OFBiz order table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/agreement_term
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.agreement_term

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `agreement_term_id` | character varying(20) | no |  | PK |  |
| `term_type_id` | character varying(20) | yes |  | FK |  |
| `agreement_id` | character varying(20) | yes |  | FK |  |
| `agreement_item_seq_id` | character varying(20) | yes |  | FK |  |
| `invoice_item_type_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `term_value` | numeric(18,3) | yes |  |  |  |
| `term_days` | numeric(20,0) | yes |  |  |  |
| `text_value` | character varying(255) | yes |  |  |  |
| `min_quantity` | double precision | yes |  |  |  |
| `max_quantity` | double precision | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `agreement_id` references [agreement](/tables/agreement.md) (`agreement_id`)
* `agreement_id, agreement_item_seq_id` references [agreement_item](/tables/agreement_item.md) (`agreement_id, agreement_item_seq_id`)
* `invoice_item_type_id` references [invoice_item_type](/tables/invoice_item_type.md) (`invoice_item_type_id`)
* `term_type_id` references [term_type](/tables/term_type.md) (`term_type_id`)

# Referenced by

* [agreement_term_attribute](/tables/agreement_term_attribute.md) via `agreement_term_id`

# Examples

```sql
SELECT * FROM "public"."agreement_term" LIMIT 10;
```
