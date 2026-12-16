---
type: PostgreSQL Table
title: public.empl_leave
description: OFBiz humanres table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/empl_leave
tags: [ofbiz, humanres]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: humanres
contains_pii: false
classified_by: rules
---

# public.empl_leave

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `leave_type_id` | character varying(20) | no |  | PK |  |
| `empl_leave_reason_type_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `approver_party_id` | character varying(20) | yes |  | FK |  |
| `leave_status` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `empl_leave_reason_type_id` references [empl_leave_reason_type](/tables/empl_leave_reason_type.md) (`empl_leave_reason_type_id`)
* `approver_party_id` references [party](/tables/party.md) (`party_id`)
* `leave_type_id` references [empl_leave_type](/tables/empl_leave_type.md) (`leave_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `leave_status` references [status_item](/tables/status_item.md) (`status_id`)

# Examples

```sql
SELECT * FROM "public"."empl_leave" LIMIT 10;
```
