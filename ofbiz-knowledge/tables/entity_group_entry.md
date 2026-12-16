---
type: PostgreSQL Table
title: public.entity_group_entry
description: OFBiz other table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/entity_group_entry
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 172
---

# public.entity_group_entry

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `entity_group_id` | character varying(20) | no |  | PK |  |
| `entity_or_package` | character varying(255) | no |  | PK |  |
| `appl_enum_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `entity_group_id` references [entity_group](/tables/entity_group.md) (`entity_group_id`)

# Examples

```sql
SELECT * FROM "public"."entity_group_entry" LIMIT 10;
```
