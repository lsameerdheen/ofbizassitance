---
type: PostgreSQL Table
title: public.picklist
description: OFBiz shipment table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/picklist
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.picklist

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `picklist_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `shipment_method_type_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `picklist_date` | timestamp with time zone | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `shipment_method_type_id` references [shipment_method_type](/tables/shipment_method_type.md) (`shipment_method_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [picklist_bin](/tables/picklist_bin.md) via `picklist_id`
* [picklist_role](/tables/picklist_role.md) via `picklist_id`
* [picklist_status](/tables/picklist_status.md) via `picklist_id`
* [picklist_status_history](/tables/picklist_status_history.md) via `picklist_id`

# Examples

```sql
SELECT * FROM "public"."picklist" LIMIT 10;
```
