---
type: PostgreSQL Table
title: public.entity_sync_include_group
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/entity_sync_include_group
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.entity_sync_include_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `entity_sync_id` | character varying(20) | no |  | PK |  |
| `entity_group_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `entity_group_id` references [entity_group](/tables/entity_group.md) (`entity_group_id`)
* `entity_sync_id` references [entity_sync](/tables/entity_sync.md) (`entity_sync_id`)

# Examples

```sql
SELECT * FROM "public"."entity_sync_include_group" LIMIT 10;
```
