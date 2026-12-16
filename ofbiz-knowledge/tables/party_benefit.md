---
type: PostgreSQL Table
title: public.party_benefit
description: OFBiz party table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_benefit
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_benefit

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `role_type_id_from` | character varying(20) | no |  | PK |  |
| `role_type_id_to` | character varying(20) | no |  | PK |  |
| `party_id_from` | character varying(20) | no |  | PK |  |
| `party_id_to` | character varying(20) | no |  | PK |  |
| `benefit_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `period_type_id` | character varying(20) | yes |  |  |  |
| `cost` | numeric(18,2) | yes |  |  |  |
| `actual_employer_paid_percent` | double precision | yes |  |  |  |
| `available_time` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `benefit_type_id` references [benefit_type](/tables/benefit_type.md) (`benefit_type_id`)
* `party_id_from, role_type_id_from` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `party_id_from` references [party](/tables/party.md) (`party_id`)
* `party_id_to, role_type_id_to` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `party_id_to` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."party_benefit" LIMIT 10;
```
