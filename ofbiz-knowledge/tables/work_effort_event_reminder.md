---
type: PostgreSQL Table
title: public.work_effort_event_reminder
description: OFBiz workeffort table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/work_effort_event_reminder
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.work_effort_event_reminder

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `work_effort_id` | character varying(20) | no |  | PK |  |
| `sequence_id` | character varying(20) | no |  | PK |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `reminder_date_time` | timestamp with time zone | yes |  |  |  |
| `repeat_count` | numeric(20,0) | yes |  |  |  |
| `repeat_interval` | numeric(20,0) | yes |  |  |  |
| `current_count` | numeric(20,0) | yes |  |  |  |
| `reminder_offset` | numeric(20,0) | yes |  |  |  |
| `locale_id` | character varying(20) | yes |  |  |  |
| `time_zone_id` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."work_effort_event_reminder" LIMIT 10;
```
