---
type: PostgreSQL Table
title: public.invoice_type
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/invoice_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.invoice_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `invoice_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [invoice_type](/tables/invoice_type.md) (`invoice_type_id`)

# Referenced by

* [invoice](/tables/invoice.md) via `invoice_type_id`
* [invoice_item_type_map](/tables/invoice_item_type_map.md) via `invoice_type_id`
* [invoice_type](/tables/invoice_type.md) via `parent_type_id`
* [invoice_type_attr](/tables/invoice_type_attr.md) via `invoice_type_id`
* [party_pref_doc_type_tpl](/tables/party_pref_doc_type_tpl.md) via `invoice_type_id`

# Examples

```sql
SELECT * FROM "public"."invoice_type" LIMIT 10;
```
