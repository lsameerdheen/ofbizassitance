---
type: PostgreSQL Table
title: public.communication_event_type
description: OFBiz party table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/communication_event_type
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.communication_event_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `communication_event_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `contact_mech_type_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_type_id` references [contact_mech_type](/tables/contact_mech_type.md) (`contact_mech_type_id`)
* `parent_type_id` references [communication_event_type](/tables/communication_event_type.md) (`communication_event_type_id`)

# Referenced by

* [communication_event](/tables/communication_event.md) via `communication_event_type_id`
* [communication_event_type](/tables/communication_event_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."communication_event_type" LIMIT 10;
```
