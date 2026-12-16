---
type: PostgreSQL Table
title: public.contact_list
description: OFBiz marketing table with 21 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/contact_list
tags: [ofbiz, marketing, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: true
classified_by: rules
---

# public.contact_list

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_list_id` | character varying(20) | no |  | PK |  |
| `contact_list_type_id` | character varying(20) | yes |  | FK |  |
| `contact_mech_type_id` | character varying(20) | yes |  | FK |  |
| `marketing_campaign_id` | character varying(20) | yes |  | FK |  |
| `contact_list_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `is_public` | character(1) | yes |  |  |  |
| `single_use` | character(1) | yes |  |  |  |
| `owner_party_id` | character varying(20) | yes |  | FK |  |
| `verify_email_from` | character varying(255) | yes |  |  |  |
| `verify_email_screen` | character varying(255) | yes |  |  |  |
| `verify_email_subject` | character varying(255) | yes |  |  |  |
| `verify_email_web_site_id` | character varying(20) | yes |  |  |  |
| `opt_out_screen` | character varying(255) | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `contact_mech_type_id` references [contact_mech_type](/tables/contact_mech_type.md) (`contact_mech_type_id`)
* `last_modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)
* `marketing_campaign_id` references [marketing_campaign](/tables/marketing_campaign.md) (`marketing_campaign_id`)
* `owner_party_id` references [party](/tables/party.md) (`party_id`)
* `contact_list_type_id` references [contact_list_type](/tables/contact_list_type.md) (`contact_list_type_id`)

# Referenced by

* [communication_event](/tables/communication_event.md) via `contact_list_id`
* [contact_list_comm_status](/tables/contact_list_comm_status.md) via `contact_list_id`
* [contact_list_party](/tables/contact_list_party.md) via `contact_list_id`
* [web_site_contact_list](/tables/web_site_contact_list.md) via `contact_list_id`

# Examples

```sql
SELECT * FROM "public"."contact_list" LIMIT 10;
```
