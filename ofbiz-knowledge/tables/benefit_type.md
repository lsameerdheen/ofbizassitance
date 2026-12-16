---
type: PostgreSQL Table
title: public.benefit_type
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/benefit_type
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.benefit_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `benefit_type_id` | character varying(20) | no |  | PK |  |
| `benefit_name` | character varying(100) | yes |  |  |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `employer_paid_percentage` | double precision | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [benefit_type](/tables/benefit_type.md) (`benefit_type_id`)

# Referenced by

* [benefit_type](/tables/benefit_type.md) via `parent_type_id`
* [party_benefit](/tables/party_benefit.md) via `benefit_type_id`

# Examples

```sql
SELECT * FROM "public"."benefit_type" LIMIT 10;
```
