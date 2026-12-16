---
type: PostgreSQL Table
title: public.payment_group
description: OFBiz accounting table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payment_group
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.payment_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_group_id` | character varying(20) | no |  | PK |  |
| `payment_group_type_id` | character varying(20) | yes |  | FK |  |
| `payment_group_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `payment_group_type_id` references [payment_group_type](/tables/payment_group_type.md) (`payment_group_type_id`)

# Referenced by

* [payment_group_member](/tables/payment_group_member.md) via `payment_group_id`

# Examples

```sql
SELECT * FROM "public"."payment_group" LIMIT 10;
```
