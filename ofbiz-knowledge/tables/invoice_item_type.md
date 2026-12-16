---
type: PostgreSQL Table
title: public.invoice_item_type
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_item_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
row_estimate: 150
---

# public.invoice_item_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_item_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `default_gl_account_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [invoice_item_type](/tables/invoice_item_type.md) (`invoice_item_type_id`)
* `default_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)

# Referenced by

* [agreement_term](/tables/agreement_term.md) via `invoice_item_type_id`
* [invoice_item](/tables/invoice_item.md) via `invoice_item_type_id`
* [invoice_item_type](/tables/invoice_item_type.md) via `parent_type_id`
* [invoice_item_type_attr](/tables/invoice_item_type_attr.md) via `invoice_item_type_id`
* [invoice_item_type_gl_account](/tables/invoice_item_type_gl_account.md) via `invoice_item_type_id`
* [invoice_item_type_map](/tables/invoice_item_type_map.md) via `invoice_item_type_id`

# Examples

```sql
SELECT * FROM "public"."invoice_item_type" LIMIT 10;
```
