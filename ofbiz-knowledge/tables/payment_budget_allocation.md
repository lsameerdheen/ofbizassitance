---
type: PostgreSQL Table
title: public.payment_budget_allocation
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_budget_allocation
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_budget_allocation

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `budget_id` | character varying(20) | no |  | PK |  |
| `budget_item_seq_id` | character varying(20) | no |  | PK |  |
| `payment_id` | character varying(20) | no |  | PK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `budget_id` references [budget](/tables/budget.md) (`budget_id`)
* `payment_id` references [payment](/tables/payment.md) (`payment_id`)

# Examples

```sql
SELECT * FROM "public"."payment_budget_allocation" LIMIT 10;
```
