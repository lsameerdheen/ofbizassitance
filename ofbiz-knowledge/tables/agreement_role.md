---
type: PostgreSQL Table
title: public.agreement_role
description: OFBiz order table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/agreement_role
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.agreement_role

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `agreement_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `agreement_id` references [agreement](/tables/agreement.md) (`agreement_id`)
* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."agreement_role" LIMIT 10;
```
