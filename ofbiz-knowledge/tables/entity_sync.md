---
type: PostgreSQL Table
title: public.entity_sync
description: OFBiz other table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/entity_sync
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.entity_sync

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `entity_sync_id` | character varying(20) | no |  | PK |  |
| `run_status_id` | character varying(20) | yes |  |  |  |
| `last_successful_synch_time` | timestamp with time zone | yes |  |  |  |
| `last_history_start_date` | timestamp with time zone | yes |  |  |  |
| `pre_offline_synch_time` | timestamp with time zone | yes |  |  |  |
| `offline_sync_split_millis` | numeric(20,0) | yes |  |  |  |
| `sync_split_millis` | numeric(20,0) | yes |  |  |  |
| `sync_end_buffer_millis` | numeric(20,0) | yes |  |  |  |
| `max_running_no_update_millis` | numeric(20,0) | yes |  |  |  |
| `target_service_name` | character varying(255) | yes |  |  |  |
| `target_delegator_name` | character varying(255) | yes |  |  |  |
| `keep_remove_info_hours` | double precision | yes |  |  |  |
| `for_pull_only` | character(1) | yes |  |  |  |
| `for_push_only` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [entity_sync_history](/tables/entity_sync_history.md) via `entity_sync_id`
* [entity_sync_include](/tables/entity_sync_include.md) via `entity_sync_id`
* [entity_sync_include_group](/tables/entity_sync_include_group.md) via `entity_sync_id`

# Examples

```sql
SELECT * FROM "public"."entity_sync" LIMIT 10;
```
