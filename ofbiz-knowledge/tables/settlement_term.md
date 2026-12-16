---
type: PostgreSQL Table
title: public.settlement_term
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/settlement_term
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.settlement_term

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `settlement_term_id` | character varying(20) | no |  | PK |  |
| `term_name` | character varying(100) | yes |  |  |  |
| `term_value` | numeric(20,0) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `settlement_term_id`

# Examples

```sql
SELECT * FROM "public"."settlement_term" LIMIT 10;
```
