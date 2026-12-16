---
type: PostgreSQL Table
title: public.subscription_comm_event
description: OFBiz marketing table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/subscription_comm_event
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.subscription_comm_event

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `subscription_id` | character varying(20) | no |  | PK |  |
| `communication_event_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `communication_event_id` references [communication_event](/tables/communication_event.md) (`communication_event_id`)
* `subscription_id` references [subscription](/tables/subscription.md) (`subscription_id`)

# Examples

```sql
SELECT * FROM "public"."subscription_comm_event" LIMIT 10;
```
