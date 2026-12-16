---
type: PostgreSQL Table
title: public.agreement_employment_appl
description: OFBiz order table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/agreement_employment_appl
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.agreement_employment_appl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `agreement_id` | character varying(20) | no |  | PK |  |
| `agreement_item_seq_id` | character varying(20) | no |  | PK |  |
| `party_id_from` | character varying(20) | no |  | PK |  |
| `party_id_to` | character varying(20) | no |  | PK |  |
| `role_type_id_from` | character varying(20) | no |  | PK |  |
| `role_type_id_to` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `agreement_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `agreement_id, agreement_item_seq_id` references [agreement_item](/tables/agreement_item.md) (`agreement_id, agreement_item_seq_id`)
* `role_type_id_from, role_type_id_to, party_id_from, party_id_to, from_date` references [employment](/tables/employment.md) (`role_type_id_from, role_type_id_to, party_id_from, party_id_to, from_date`)

# Examples

```sql
SELECT * FROM "public"."agreement_employment_appl" LIMIT 10;
```
