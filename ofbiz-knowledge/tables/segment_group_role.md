---
type: PostgreSQL Table
title: public.segment_group_role
description: OFBiz marketing table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/segment_group_role
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.segment_group_role

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `segment_group_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `segment_group_id` references [segment_group](/tables/segment_group.md) (`segment_group_id`)

# Examples

```sql
SELECT * FROM "public"."segment_group_role" LIMIT 10;
```
