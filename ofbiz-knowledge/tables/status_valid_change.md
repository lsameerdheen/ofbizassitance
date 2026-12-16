---
type: PostgreSQL Table
title: public.status_valid_change
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/status_valid_change
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 336
---

# public.status_valid_change

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `status_id` | character varying(20) | no |  | PK |  |
| `status_id_to` | character varying(20) | no |  | PK |  |
| `condition_expression` | character varying(255) | yes |  |  |  |
| `transition_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `status_id_to` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [picklist_status_history](/tables/picklist_status_history.md) via `status_id, status_id_to`

# Examples

```sql
SELECT * FROM "public"."status_valid_change" LIMIT 10;
```
