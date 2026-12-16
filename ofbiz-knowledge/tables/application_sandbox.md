---
type: PostgreSQL Table
title: public.application_sandbox
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/application_sandbox
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.application_sandbox

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `application_id` | character varying(20) | no |  | PK |  |
| `work_effort_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  | FK |  |
| `runtime_data_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `runtime_data_id` references [runtime_data](/tables/runtime_data.md) (`runtime_data_id`)
* `work_effort_id, party_id, role_type_id, from_date` references [work_effort_party_assignment](/tables/work_effort_party_assignment.md) (`work_effort_id, party_id, role_type_id, from_date`)

# Examples

```sql
SELECT * FROM "public"."application_sandbox" LIMIT 10;
```
