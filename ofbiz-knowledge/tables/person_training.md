---
type: PostgreSQL Table
title: public.person_training
description: OFBiz humanres table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/person_training
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.person_training

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `training_request_id` | character varying(20) | yes |  | FK |  |
| `training_class_type_id` | character varying(20) | no |  | PK |  |
| `work_effort_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `approver_id` | character varying(20) | yes |  | FK |  |
| `approval_status` | character varying(60) | yes |  |  |  |
| `reason` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `approver_id` references [person](/tables/person.md) (`party_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `training_class_type_id` references [training_class_type](/tables/training_class_type.md) (`training_class_type_id`)
* `training_request_id` references [training_request](/tables/training_request.md) (`training_request_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."person_training" LIMIT 10;
```
