---
type: PostgreSQL Table
title: public.invoice_item_assoc_type
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_item_assoc_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.invoice_item_assoc_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_item_assoc_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [invoice_item_assoc_type](/tables/invoice_item_assoc_type.md) (`invoice_item_assoc_type_id`)

# Referenced by

* [invoice_item_assoc](/tables/invoice_item_assoc.md) via `invoice_item_assoc_type_id`
* [invoice_item_assoc_type](/tables/invoice_item_assoc_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."invoice_item_assoc_type" LIMIT 10;
```
