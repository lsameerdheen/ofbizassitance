---
type: PostgreSQL Table
title: public.quote_term
description: OFBiz order table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote_term
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote_term

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `term_type_id` | character varying(20) | no |  | PK |  |
| `quote_id` | character varying(20) | no |  | PK |  |
| `quote_item_seq_id` | character varying(20) | no |  | PK |  |
| `term_value` | numeric(20,0) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  |  |  |
| `term_days` | numeric(20,0) | yes |  |  |  |
| `text_value` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `quote_id` references [quote](/tables/quote.md) (`quote_id`)
* `term_type_id` references [term_type](/tables/term_type.md) (`term_type_id`)

# Referenced by

* [quote_term_attribute](/tables/quote_term_attribute.md) via `term_type_id, quote_id, quote_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."quote_term" LIMIT 10;
```
