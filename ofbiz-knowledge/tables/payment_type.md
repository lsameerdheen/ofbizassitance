---
type: PostgreSQL Table
title: public.payment_type
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [payment_type](/tables/payment_type.md) (`payment_type_id`)

# Referenced by

* [payment](/tables/payment.md) via `payment_type_id`
* [payment_gl_account_type_map](/tables/payment_gl_account_type_map.md) via `payment_type_id`
* [payment_type](/tables/payment_type.md) via `parent_type_id`
* [payment_type_attr](/tables/payment_type_attr.md) via `payment_type_id`

# Examples

```sql
SELECT * FROM "public"."payment_type" LIMIT 10;
```
