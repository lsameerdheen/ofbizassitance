---
type: PostgreSQL Table
title: public.entity_group
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/entity_group
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.entity_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `entity_group_id` | character varying(20) | no |  | PK |  |
| `entity_group_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [entity_group_entry](/tables/entity_group_entry.md) via `entity_group_id`
* [entity_sync_include_group](/tables/entity_sync_include_group.md) via `entity_group_id`

# Examples

```sql
SELECT * FROM "public"."entity_group" LIMIT 10;
```
