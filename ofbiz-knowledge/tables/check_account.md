---
type: PostgreSQL Table
title: public.check_account
description: OFBiz accounting table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/check_account
tags: [ofbiz, accounting, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: true
classified_by: rules
---

# public.check_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_method_id` | character varying(20) | no |  | PK |  |
| `bank_name` | character varying(100) | yes |  |  |  |
| `routing_number` | character varying(60) | yes |  |  |  |
| `account_type` | character varying(60) | yes |  |  |  |
| `account_number` | character varying(255) | yes |  |  |  |
| `name_on_account` | character varying(100) | yes |  |  |  |
| `company_name_on_account` | character varying(100) | yes |  |  |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `branch_code` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)

# Examples

```sql
SELECT * FROM "public"."check_account" LIMIT 10;
```
