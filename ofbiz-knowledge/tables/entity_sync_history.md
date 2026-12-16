---
type: PostgreSQL Table
title: public.entity_sync_history
description: OFBiz other table with 30 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/entity_sync_history
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.entity_sync_history

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `entity_sync_id` | character varying(20) | no |  | PK |  |
| `start_date` | timestamp with time zone | no |  | PK |  |
| `run_status_id` | character varying(20) | yes |  |  |  |
| `beginning_synch_time` | timestamp with time zone | yes |  |  |  |
| `last_successful_synch_time` | timestamp with time zone | yes |  |  |  |
| `last_candidate_end_time` | timestamp with time zone | yes |  |  |  |
| `last_split_start_time` | numeric(20,0) | yes |  |  |  |
| `to_create_inserted` | numeric(20,0) | yes |  |  |  |
| `to_create_updated` | numeric(20,0) | yes |  |  |  |
| `to_create_not_updated` | numeric(20,0) | yes |  |  |  |
| `to_store_inserted` | numeric(20,0) | yes |  |  |  |
| `to_store_updated` | numeric(20,0) | yes |  |  |  |
| `to_store_not_updated` | numeric(20,0) | yes |  |  |  |
| `to_remove_deleted` | numeric(20,0) | yes |  |  |  |
| `to_remove_already_deleted` | numeric(20,0) | yes |  |  |  |
| `total_rows_exported` | numeric(20,0) | yes |  |  |  |
| `total_rows_to_create` | numeric(20,0) | yes |  |  |  |
| `total_rows_to_store` | numeric(20,0) | yes |  |  |  |
| `total_rows_to_remove` | numeric(20,0) | yes |  |  |  |
| `total_splits` | numeric(20,0) | yes |  |  |  |
| `total_store_calls` | numeric(20,0) | yes |  |  |  |
| `running_time_millis` | numeric(20,0) | yes |  |  |  |
| `per_split_min_millis` | numeric(20,0) | yes |  |  |  |
| `per_split_max_millis` | numeric(20,0) | yes |  |  |  |
| `per_split_min_items` | numeric(20,0) | yes |  |  |  |
| `per_split_max_items` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `entity_sync_id` references [entity_sync](/tables/entity_sync.md) (`entity_sync_id`)

# Examples

```sql
SELECT * FROM "public"."entity_sync_history" LIMIT 10;
```
