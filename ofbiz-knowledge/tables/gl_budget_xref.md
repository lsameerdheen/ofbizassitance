---
type: PostgreSQL Table
title: public.gl_budget_xref
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_budget_xref
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.gl_budget_xref

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_id` | character varying(20) | no |  | PK |  |
| `budget_item_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `allocation_percentage` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `budget_item_type_id` references [budget_item_type](/tables/budget_item_type.md) (`budget_item_type_id`)
* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)

# Examples

```sql
SELECT * FROM "public"."gl_budget_xref" LIMIT 10;
```
