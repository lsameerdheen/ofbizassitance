---
type: PostgreSQL Table
title: public.party_skill
description: OFBiz party table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_skill
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_skill

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `skill_type_id` | character varying(20) | no |  | PK |  |
| `years_experience` | numeric(20,0) | yes |  |  |  |
| `rating` | numeric(20,0) | yes |  |  |  |
| `skill_level` | numeric(20,0) | yes |  |  |  |
| `started_using_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `skill_type_id` references [skill_type](/tables/skill_type.md) (`skill_type_id`)

# Examples

```sql
SELECT * FROM "public"."party_skill" LIMIT 10;
```
