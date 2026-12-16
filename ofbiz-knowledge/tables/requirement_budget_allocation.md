---
type: PostgreSQL Table
title: public.requirement_budget_allocation
description: OFBiz order table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/requirement_budget_allocation
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.requirement_budget_allocation

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `budget_id` | character varying(20) | no |  | PK |  |
| `budget_item_seq_id` | character varying(20) | no |  | PK |  |
| `requirement_id` | character varying(20) | no |  | PK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `budget_id, budget_item_seq_id` references [budget_item](/tables/budget_item.md) (`budget_id, budget_item_seq_id`)
* `requirement_id` references [requirement](/tables/requirement.md) (`requirement_id`)

# Examples

```sql
SELECT * FROM "public"."requirement_budget_allocation" LIMIT 10;
```
