---
type: PostgreSQL Table
title: public.perf_review
description: OFBiz humanres table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/perf_review
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.perf_review

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `employee_party_id` | character varying(20) | no |  | PK |  |
| `employee_role_type_id` | character varying(20) | no |  | PK |  |
| `perf_review_id` | character varying(20) | no |  | PK |  |
| `manager_party_id` | character varying(20) | yes |  | FK |  |
| `manager_role_type_id` | character varying(20) | yes |  |  |  |
| `payment_id` | character varying(20) | yes |  | FK |  |
| `empl_position_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `employee_party_id, employee_role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `employee_party_id` references [party](/tables/party.md) (`party_id`)
* `manager_party_id` references [party](/tables/party.md) (`party_id`)
* `payment_id` references [payment](/tables/payment.md) (`payment_id`)

# Referenced by

* [perf_review_item](/tables/perf_review_item.md) via `employee_party_id, employee_role_type_id, perf_review_id`

# Examples

```sql
SELECT * FROM "public"."perf_review" LIMIT 10;
```
