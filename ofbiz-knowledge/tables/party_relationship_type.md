---
type: PostgreSQL Table
title: public.party_relationship_type
description: OFBiz party table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_relationship_type
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_relationship_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_relationship_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `party_relationship_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `role_type_id_valid_from` | character varying(20) | yes |  | FK |  |
| `role_type_id_valid_to` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [party_relationship_type](/tables/party_relationship_type.md) (`party_relationship_type_id`)
* `role_type_id_valid_from` references [role_type](/tables/role_type.md) (`role_type_id`)
* `role_type_id_valid_to` references [role_type](/tables/role_type.md) (`role_type_id`)

# Referenced by

* [party_relationship](/tables/party_relationship.md) via `party_relationship_type_id`
* [party_relationship_type](/tables/party_relationship_type.md) via `parent_type_id`

# Examples

```sql
SELECT * FROM "public"."party_relationship_type" LIMIT 10;
```
