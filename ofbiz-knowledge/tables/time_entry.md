---
type: PostgreSQL Table
title: public.time_entry
description: OFBiz workeffort table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/time_entry
tags: [ofbiz, workeffort]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: workeffort
contains_pii: false
classified_by: rules
---

# public.time_entry

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `time_entry_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `rate_type_id` | character varying(20) | yes |  | FK |  |
| `work_effort_id` | character varying(20) | yes |  | FK |  |
| `timesheet_id` | character varying(20) | yes |  | FK |  |
| `invoice_id` | character varying(20) | yes |  | FK |  |
| `invoice_item_seq_id` | character varying(20) | yes |  | FK |  |
| `hours` | double precision | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `plan_hours` | double precision | yes |  |  |  |

# Relationships

* `invoice_id, invoice_item_seq_id` references [invoice_item](/tables/invoice_item.md) (`invoice_id, invoice_item_seq_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `rate_type_id` references [rate_type](/tables/rate_type.md) (`rate_type_id`)
* `timesheet_id` references [timesheet](/tables/timesheet.md) (`timesheet_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Examples

```sql
SELECT * FROM "public"."time_entry" LIMIT 10;
```
