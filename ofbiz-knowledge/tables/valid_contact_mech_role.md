---
type: PostgreSQL Table
title: public.valid_contact_mech_role
description: OFBiz party table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/valid_contact_mech_role
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.valid_contact_mech_role

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `role_type_id` | character varying(20) | no |  | PK |  |
| `contact_mech_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_type_id` references [contact_mech_type](/tables/contact_mech_type.md) (`contact_mech_type_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)

# Examples

```sql
SELECT * FROM "public"."valid_contact_mech_role" LIMIT 10;
```
