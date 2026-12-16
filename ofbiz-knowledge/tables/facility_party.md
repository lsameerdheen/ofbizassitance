---
type: PostgreSQL Table
title: public.facility_party
description: OFBiz facility_inventory table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/facility_party
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.facility_party

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `facility_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)

# Examples

```sql
SELECT * FROM "public"."facility_party" LIMIT 10;
```
