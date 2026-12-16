---
type: PostgreSQL Table
title: public.facility_contact_mech_purpose
description: OFBiz facility_inventory table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/facility_contact_mech_purpose
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.facility_contact_mech_purpose

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `facility_id` | character varying(20) | no |  | PK |  |
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `contact_mech_purpose_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `contact_mech_purpose_type_id` references [contact_mech_purpose_type](/tables/contact_mech_purpose_type.md) (`contact_mech_purpose_type_id`)

# Examples

```sql
SELECT * FROM "public"."facility_contact_mech_purpose" LIMIT 10;
```
