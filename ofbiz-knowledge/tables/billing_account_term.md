---
type: PostgreSQL Table
title: public.billing_account_term
description: OFBiz accounting table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/billing_account_term
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.billing_account_term

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `billing_account_term_id` | character varying(20) | no |  | PK |  |
| `billing_account_id` | character varying(20) | yes |  | FK |  |
| `term_type_id` | character varying(20) | yes |  | FK |  |
| `term_value` | numeric(18,2) | yes |  |  |  |
| `term_days` | numeric(20,0) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `billing_account_id` references [billing_account](/tables/billing_account.md) (`billing_account_id`)
* `term_type_id` references [term_type](/tables/term_type.md) (`term_type_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [billing_account_term_attr](/tables/billing_account_term_attr.md) via `billing_account_term_id`

# Examples

```sql
SELECT * FROM "public"."billing_account_term" LIMIT 10;
```
