---
type: PostgreSQL Table
title: public.payroll_preference
description: OFBiz humanres table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/payroll_preference
tags: [ofbiz, humanres, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: true
classified_by: rules
---

# public.payroll_preference

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `payroll_preference_seq_id` | character varying(20) | no |  | PK |  |
| `deduction_type_id` | character varying(20) | yes |  |  |  |
| `payment_method_type_id` | character varying(20) | yes |  |  |  |
| `period_type_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `percentage` | double precision | yes |  |  |  |
| `flat_amount` | numeric(18,2) | yes |  |  |  |
| `routing_number` | character varying(60) | yes |  |  |  |
| `account_number` | character varying(60) | yes |  |  |  |
| `bank_name` | character varying(100) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id` references [party](/tables/party.md) (`party_id`)
* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)

# Examples

```sql
SELECT * FROM "public"."payroll_preference" LIMIT 10;
```
