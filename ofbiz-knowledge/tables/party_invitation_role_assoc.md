---
type: PostgreSQL Table
title: public.party_invitation_role_assoc
description: OFBiz party table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_invitation_role_assoc
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_invitation_role_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_invitation_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_invitation_id` references [party_invitation](/tables/party_invitation.md) (`party_invitation_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)

# Examples

```sql
SELECT * FROM "public"."party_invitation_role_assoc" LIMIT 10;
```
