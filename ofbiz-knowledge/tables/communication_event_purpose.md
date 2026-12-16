---
type: PostgreSQL Table
title: public.communication_event_purpose
description: OFBiz party table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/communication_event_purpose
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.communication_event_purpose

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `communication_event_prp_typ_id` | character varying(20) | no |  | PK |  |
| `communication_event_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `communication_event_id` references [communication_event](/tables/communication_event.md) (`communication_event_id`)
* `communication_event_prp_typ_id` references [communication_event_prp_typ](/tables/communication_event_prp_typ.md) (`communication_event_prp_typ_id`)

# Examples

```sql
SELECT * FROM "public"."communication_event_purpose" LIMIT 10;
```
