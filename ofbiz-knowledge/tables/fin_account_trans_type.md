---
type: PostgreSQL Table
title: public.fin_account_trans_type
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fin_account_trans_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fin_account_trans_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fin_account_trans_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [fin_account_trans_type](/tables/fin_account_trans_type.md) (`fin_account_trans_type_id`)

# Referenced by

* [fin_account_trans](/tables/fin_account_trans.md) via `fin_account_trans_type_id`
* [fin_account_trans_type](/tables/fin_account_trans_type.md) via `parent_type_id`
* [fin_account_trans_type_attr](/tables/fin_account_trans_type_attr.md) via `fin_account_trans_type_id`

# Examples

```sql
SELECT * FROM "public"."fin_account_trans_type" LIMIT 10;
```
