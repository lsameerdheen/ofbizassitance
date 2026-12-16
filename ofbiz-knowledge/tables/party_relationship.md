---
type: PostgreSQL Table
title: public.party_relationship
description: OFBiz party table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_relationship
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
row_estimate: 57
---

# public.party_relationship

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id_from` | character varying(20) | no |  | PK |  |
| `party_id_to` | character varying(20) | no |  | PK |  |
| `role_type_id_from` | character varying(20) | no |  | PK |  |
| `role_type_id_to` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `relationship_name` | character varying(100) | yes |  |  |  |
| `security_group_id` | character varying(20) | yes |  | FK |  |
| `priority_type_id` | character varying(20) | yes |  | FK |  |
| `party_relationship_type_id` | character varying(20) | yes |  | FK |  |
| `permissions_enum_id` | character varying(20) | yes |  |  |  |
| `position_title` | character varying(100) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id_from, role_type_id_from` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `priority_type_id` references [priority_type](/tables/priority_type.md) (`priority_type_id`)
* `security_group_id` references [security_group](/tables/security_group.md) (`group_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `party_id_to, role_type_id_to` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `party_relationship_type_id` references [party_relationship_type](/tables/party_relationship_type.md) (`party_relationship_type_id`)

# Examples

```sql
SELECT * FROM "public"."party_relationship" LIMIT 10;
```
