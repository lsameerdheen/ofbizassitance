---
type: PostgreSQL Table
title: public.communication_event
description: OFBiz party table with 31 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/communication_event
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.communication_event

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `communication_event_id` | character varying(20) | no |  | PK |  |
| `communication_event_type_id` | character varying(20) | yes |  | FK |  |
| `orig_comm_event_id` | character varying(20) | yes |  |  |  |
| `parent_comm_event_id` | character varying(20) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `contact_mech_type_id` | character varying(20) | yes |  | FK |  |
| `contact_mech_id_from` | character varying(20) | yes |  | FK |  |
| `contact_mech_id_to` | character varying(20) | yes |  | FK |  |
| `role_type_id_from` | character varying(20) | yes |  | FK |  |
| `role_type_id_to` | character varying(20) | yes |  | FK |  |
| `party_id_from` | character varying(20) | yes |  | FK |  |
| `party_id_to` | character varying(20) | yes |  | FK |  |
| `entry_date` | timestamp with time zone | yes |  |  |  |
| `datetime_started` | timestamp with time zone | yes |  |  |  |
| `datetime_ended` | timestamp with time zone | yes |  |  |  |
| `subject` | character varying(255) | yes |  |  |  |
| `content_mime_type_id` | character varying(255) | yes |  | FK |  |
| `content` | text | yes |  |  |  |
| `note` | character varying(255) | yes |  |  |  |
| `reason_enum_id` | character varying(20) | yes |  | FK |  |
| `contact_list_id` | character varying(20) | yes |  | FK |  |
| `header_string` | text | yes |  |  |  |
| `from_string` | text | yes |  |  |  |
| `to_string` | text | yes |  |  |  |
| `cc_string` | text | yes |  |  |  |
| `bcc_string` | text | yes |  |  |  |
| `message_id` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_list_id` references [contact_list](/tables/contact_list.md) (`contact_list_id`)
* `contact_mech_type_id` references [contact_mech_type](/tables/contact_mech_type.md) (`contact_mech_type_id`)
* `contact_mech_id_from` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `party_id_from` references [party](/tables/party.md) (`party_id`)
* `role_type_id_from` references [role_type](/tables/role_type.md) (`role_type_id`)
* `content_mime_type_id` references [mime_type](/tables/mime_type.md) (`mime_type_id`)
* `reason_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `contact_mech_id_to` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `party_id_to` references [party](/tables/party.md) (`party_id`)
* `role_type_id_to` references [role_type](/tables/role_type.md) (`role_type_id`)
* `communication_event_type_id` references [communication_event_type](/tables/communication_event_type.md) (`communication_event_type_id`)

# Referenced by

* [comm_event_content_assoc](/tables/comm_event_content_assoc.md) via `communication_event_id`
* [communication_event_order](/tables/communication_event_order.md) via `communication_event_id`
* [communication_event_product](/tables/communication_event_product.md) via `communication_event_id`
* [communication_event_purpose](/tables/communication_event_purpose.md) via `communication_event_id`
* [communication_event_return](/tables/communication_event_return.md) via `communication_event_id`
* [communication_event_role](/tables/communication_event_role.md) via `communication_event_id`
* [communication_event_work_eff](/tables/communication_event_work_eff.md) via `communication_event_id`
* [contact_list_comm_status](/tables/contact_list_comm_status.md) via `communication_event_id`
* [cust_request_comm_event](/tables/cust_request_comm_event.md) via `communication_event_id`
* [party_need](/tables/party_need.md) via `communication_event_id`
* [subscription_comm_event](/tables/subscription_comm_event.md) via `communication_event_id`

# Examples

```sql
SELECT * FROM "public"."communication_event" LIMIT 10;
```
