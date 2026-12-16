---
type: PostgreSQL Table
title: public.payment_group_member
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_group_member
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_group_member

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_group_id` | character varying(20) | no |  | PK |  |
| `payment_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `payment_id` references [payment](/tables/payment.md) (`payment_id`)
* `payment_group_id` references [payment_group](/tables/payment_group.md) (`payment_group_id`)

# Examples

```sql
SELECT * FROM "public"."payment_group_member" LIMIT 10;
```
