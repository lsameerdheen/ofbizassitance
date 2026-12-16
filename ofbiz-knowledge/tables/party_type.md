---
type: PostgreSQL Table
title: public.party_type
description: OFBiz party table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_type
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [party_type](/tables/party_type.md) (`party_type_id`)

# Referenced by

* [party](/tables/party.md) via `party_type_id`
* [party_need](/tables/party_need.md) via `party_type_id`
* [party_type](/tables/party_type.md) via `parent_type_id`
* [party_type_attr](/tables/party_type_attr.md) via `party_type_id`

# Examples

```sql
SELECT * FROM "public"."party_type" LIMIT 10;
```
