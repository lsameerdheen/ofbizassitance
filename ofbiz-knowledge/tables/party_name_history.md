---
type: PostgreSQL Table
title: public.party_name_history
description: OFBiz party table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_name_history
tags: [ofbiz, party, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: true
classified_by: rules
---

# public.party_name_history

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `change_date` | timestamp with time zone | no |  | PK |  |
| `group_name` | character varying(100) | yes |  |  |  |
| `first_name` | character varying(100) | yes |  |  |  |
| `middle_name` | character varying(100) | yes |  |  |  |
| `last_name` | character varying(100) | yes |  |  |  |
| `personal_title` | character varying(100) | yes |  |  |  |
| `suffix` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."party_name_history" LIMIT 10;
```
