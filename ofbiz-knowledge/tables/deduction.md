---
type: PostgreSQL Table
title: public.deduction
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/deduction
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.deduction

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `deduction_id` | character varying(20) | no |  | PK |  |
| `deduction_type_id` | character varying(20) | yes |  | FK |  |
| `payment_id` | character varying(20) | yes |  | FK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `deduction_type_id` references [deduction_type](/tables/deduction_type.md) (`deduction_type_id`)
* `payment_id` references [payment](/tables/payment.md) (`payment_id`)

# Examples

```sql
SELECT * FROM "public"."deduction" LIMIT 10;
```
