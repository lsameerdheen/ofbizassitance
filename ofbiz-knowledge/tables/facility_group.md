---
type: PostgreSQL Table
title: public.facility_group
description: OFBiz facility_inventory table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/facility_group
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.facility_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `facility_group_id` | character varying(20) | no |  | PK |  |
| `facility_group_type_id` | character varying(20) | yes |  | FK |  |
| `primary_parent_group_id` | character varying(20) | yes |  | FK |  |
| `facility_group_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `primary_parent_group_id` references [facility_group](/tables/facility_group.md) (`facility_group_id`)
* `facility_group_type_id` references [facility_group_type](/tables/facility_group_type.md) (`facility_group_type_id`)

# Referenced by

* [facility](/tables/facility.md) via `primary_facility_group_id`
* [facility_group](/tables/facility_group.md) via `primary_parent_group_id`
* [facility_group_member](/tables/facility_group_member.md) via `facility_group_id`
* [facility_group_role](/tables/facility_group_role.md) via `facility_group_id`
* [facility_group_rollup](/tables/facility_group_rollup.md) via `facility_group_id`
* [facility_group_rollup](/tables/facility_group_rollup.md) via `parent_facility_group_id`

# Examples

```sql
SELECT * FROM "public"."facility_group" LIMIT 10;
```
