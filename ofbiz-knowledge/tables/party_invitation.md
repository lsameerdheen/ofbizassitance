---
type: PostgreSQL Table
title: public.party_invitation
description: OFBiz party table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_invitation
tags: [ofbiz, party, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: true
classified_by: rules
---

# public.party_invitation

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_invitation_id` | character varying(20) | no |  | PK |  |
| `party_id_from` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  |  |  |
| `to_name` | character varying(100) | yes |  |  |  |
| `email_address` | character varying(255) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `last_invite_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id_from` references [party](/tables/party.md) (`party_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [party_invitation_group_assoc](/tables/party_invitation_group_assoc.md) via `party_invitation_id`
* [party_invitation_role_assoc](/tables/party_invitation_role_assoc.md) via `party_invitation_id`

# Examples

```sql
SELECT * FROM "public"."party_invitation" LIMIT 10;
```
