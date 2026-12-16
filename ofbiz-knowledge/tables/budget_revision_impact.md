---
type: PostgreSQL Table
title: public.budget_revision_impact
description: OFBiz accounting table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/budget_revision_impact
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.budget_revision_impact

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `budget_id` | character varying(20) | no |  | PK |  |
| `budget_item_seq_id` | character varying(20) | no |  | PK |  |
| `revision_seq_id` | character varying(20) | no |  | PK |  |
| `revised_amount` | numeric(18,2) | yes |  |  |  |
| `add_delete_flag` | character(1) | yes |  |  |  |
| `revision_reason` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `budget_id` references [budget](/tables/budget.md) (`budget_id`)
* `budget_id, budget_item_seq_id` references [budget_item](/tables/budget_item.md) (`budget_id, budget_item_seq_id`)
* `budget_id, revision_seq_id` references [budget_revision](/tables/budget_revision.md) (`budget_id, revision_seq_id`)

# Examples

```sql
SELECT * FROM "public"."budget_revision_impact" LIMIT 10;
```
