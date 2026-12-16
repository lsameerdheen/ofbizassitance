---
type: PostgreSQL Table
title: public.gl_reconciliation_entry
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_reconciliation_entry
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_reconciliation_entry

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_reconciliation_id` | character varying(20) | no |  | PK |  |
| `acctg_trans_id` | character varying(20) | no |  | PK |  |
| `acctg_trans_entry_seq_id` | character varying(20) | no |  | PK |  |
| `reconciled_amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `acctg_trans_id, acctg_trans_entry_seq_id` references [acctg_trans_entry](/tables/acctg_trans_entry.md) (`acctg_trans_id, acctg_trans_entry_seq_id`)
* `gl_reconciliation_id` references [gl_reconciliation](/tables/gl_reconciliation.md) (`gl_reconciliation_id`)

# Examples

```sql
SELECT * FROM "public"."gl_reconciliation_entry" LIMIT 10;
```
