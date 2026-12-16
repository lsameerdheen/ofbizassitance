---
type: PostgreSQL Table
title: public.employment_app
description: OFBiz humanres table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/employment_app
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.employment_app

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `application_id` | character varying(20) | no |  | PK |  |
| `empl_position_id` | character varying(20) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  |  |  |
| `employment_app_source_type_id` | character varying(20) | yes |  |  |  |
| `applying_party_id` | character varying(20) | yes |  |  |  |
| `referred_by_party_id` | character varying(20) | yes |  |  |  |
| `application_date` | timestamp with time zone | yes |  |  |  |
| `approver_party_id` | character varying(20) | yes |  | FK |  |
| `job_requisition_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `approver_party_id` references [party](/tables/party.md) (`party_id`)
* `job_requisition_id` references [job_requisition](/tables/job_requisition.md) (`job_requisition_id`)

# Examples

```sql
SELECT * FROM "public"."employment_app" LIMIT 10;
```
