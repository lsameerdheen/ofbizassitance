---
type: PostgreSQL Table
title: public.person
description: OFBiz party table with 37 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/person
tags: [ofbiz, party, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: true
classified_by: rules
row_estimate: 53
---

# public.person

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `salutation` | character varying(100) | yes |  |  |  |
| `first_name` | character varying(100) | yes |  |  |  |
| `middle_name` | character varying(100) | yes |  |  |  |
| `last_name` | character varying(100) | yes |  |  |  |
| `personal_title` | character varying(100) | yes |  |  |  |
| `suffix` | character varying(100) | yes |  |  |  |
| `nickname` | character varying(100) | yes |  |  |  |
| `first_name_local` | character varying(100) | yes |  |  |  |
| `middle_name_local` | character varying(100) | yes |  |  |  |
| `last_name_local` | character varying(100) | yes |  |  |  |
| `other_local` | character varying(100) | yes |  |  |  |
| `member_id` | character varying(20) | yes |  |  |  |
| `gender` | character(1) | yes |  |  |  |
| `birth_date` | date | yes |  |  |  |
| `deceased_date` | date | yes |  |  |  |
| `height` | double precision | yes |  |  |  |
| `weight` | double precision | yes |  |  |  |
| `mothers_maiden_name` | character varying(255) | yes |  |  |  |
| `marital_status_enum_id` | character varying(20) | yes |  |  |  |
| `marital_status_type_id` | character varying(20) | yes |  | FK |  |
| `social_security_number` | character varying(255) | yes |  |  |  |
| `passport_number` | character varying(255) | yes |  |  |  |
| `passport_expire_date` | date | yes |  |  |  |
| `total_years_work_experience` | double precision | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `employment_status_enum_id` | character varying(20) | yes |  | FK |  |
| `residence_status_enum_id` | character varying(20) | yes |  | FK |  |
| `occupation` | character varying(100) | yes |  |  |  |
| `years_with_employer` | numeric(20,0) | yes |  |  |  |
| `months_with_employer` | numeric(20,0) | yes |  |  |  |
| `existing_customer` | character(1) | yes |  |  |  |
| `card_id` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `employment_status_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `marital_status_type_id` references [marital_status_type](/tables/marital_status_type.md) (`marital_status_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `residence_status_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Referenced by

* [person_training](/tables/person_training.md) via `approver_id`

# Examples

```sql
SELECT * FROM "public"."person" LIMIT 10;
```
