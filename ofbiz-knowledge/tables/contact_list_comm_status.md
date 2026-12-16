---
type: PostgreSQL Table
title: public.contact_list_comm_status
description: OFBiz marketing table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/contact_list_comm_status
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.contact_list_comm_status

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_list_id` | character varying(20) | no |  | PK |  |
| `communication_event_id` | character varying(20) | no |  | PK |  |
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `message_id` | character varying(255) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `change_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `communication_event_id` references [communication_event](/tables/communication_event.md) (`communication_event_id`)
* `contact_list_id` references [contact_list](/tables/contact_list.md) (`contact_list_id`)
* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `change_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."contact_list_comm_status" LIMIT 10;
```
