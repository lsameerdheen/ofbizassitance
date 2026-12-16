---
type: PostgreSQL Table
title: public.contact_mech_type
description: OFBiz party table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/contact_mech_type
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.contact_mech_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_mech_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [contact_mech_type](/tables/contact_mech_type.md) (`contact_mech_type_id`)

# Referenced by

* [communication_event](/tables/communication_event.md) via `contact_mech_type_id`
* [communication_event_type](/tables/communication_event_type.md) via `contact_mech_type_id`
* [contact_list](/tables/contact_list.md) via `contact_mech_type_id`
* [contact_mech](/tables/contact_mech.md) via `contact_mech_type_id`
* [contact_mech_type](/tables/contact_mech_type.md) via `parent_type_id`
* [contact_mech_type_attr](/tables/contact_mech_type_attr.md) via `contact_mech_type_id`
* [contact_mech_type_purpose](/tables/contact_mech_type_purpose.md) via `contact_mech_type_id`
* [valid_contact_mech_role](/tables/valid_contact_mech_role.md) via `contact_mech_type_id`

# Examples

```sql
SELECT * FROM "public"."contact_mech_type" LIMIT 10;
```
