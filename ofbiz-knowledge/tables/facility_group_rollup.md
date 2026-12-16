---
type: PostgreSQL Table
title: public.facility_group_rollup
description: OFBiz facility_inventory table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/facility_group_rollup
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.facility_group_rollup

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `facility_group_id` | character varying(20) | no |  | PK |  |
| `parent_facility_group_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_group_id` references [facility_group](/tables/facility_group.md) (`facility_group_id`)
* `parent_facility_group_id` references [facility_group](/tables/facility_group.md) (`facility_group_id`)

# Examples

```sql
SELECT * FROM "public"."facility_group_rollup" LIMIT 10;
```
