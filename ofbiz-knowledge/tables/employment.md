---
type: PostgreSQL Table
title: public.employment
description: OFBiz humanres table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/employment
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.employment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `role_type_id_from` | character varying(20) | no |  | PK |  |
| `role_type_id_to` | character varying(20) | no |  | PK |  |
| `party_id_from` | character varying(20) | no |  | PK |  |
| `party_id_to` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `termination_reason_id` | character varying(20) | yes |  |  |  |
| `termination_type_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id_from, role_type_id_from` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `party_id_from` references [party](/tables/party.md) (`party_id`)
* `party_id_to, role_type_id_to` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `party_id_to` references [party](/tables/party.md) (`party_id`)

# Referenced by

* [agreement_employment_appl](/tables/agreement_employment_appl.md) via `role_type_id_from, role_type_id_to, party_id_from, party_id_to, from_date`
* [pay_history](/tables/pay_history.md) via `role_type_id_from, role_type_id_to, party_id_from, party_id_to, empl_from_date`

# Examples

```sql
SELECT * FROM "public"."employment" LIMIT 10;
```
