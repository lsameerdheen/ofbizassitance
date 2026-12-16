---
type: PostgreSQL Table
title: public.communication_event_prp_typ
description: OFBiz party table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/communication_event_prp_typ
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.communication_event_prp_typ

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `communication_event_prp_typ_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [communication_event_prp_typ](/tables/communication_event_prp_typ.md) (`communication_event_prp_typ_id`)

# Referenced by

* [communication_event_prp_typ](/tables/communication_event_prp_typ.md) via `parent_type_id`
* [communication_event_purpose](/tables/communication_event_purpose.md) via `communication_event_prp_typ_id`

# Examples

```sql
SELECT * FROM "public"."communication_event_prp_typ" LIMIT 10;
```
