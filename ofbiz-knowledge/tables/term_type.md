---
type: PostgreSQL Table
title: public.term_type
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/term_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 55
---

# public.term_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `term_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [term_type](/tables/term_type.md) (`term_type_id`)

# Referenced by

* [agreement_term](/tables/agreement_term.md) via `term_type_id`
* [billing_account_term](/tables/billing_account_term.md) via `term_type_id`
* [invoice_term](/tables/invoice_term.md) via `term_type_id`
* [order_term](/tables/order_term.md) via `term_type_id`
* [quote_term](/tables/quote_term.md) via `term_type_id`
* [term_type](/tables/term_type.md) via `parent_type_id`
* [term_type_attr](/tables/term_type_attr.md) via `term_type_id`

# Examples

```sql
SELECT * FROM "public"."term_type" LIMIT 10;
```
