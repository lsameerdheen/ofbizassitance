---
type: PostgreSQL Table
title: public.picklist_status_history
description: OFBiz shipment table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/picklist_status_history
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.picklist_status_history

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `picklist_id` | character varying(20) | no |  | PK |  |
| `change_date` | timestamp with time zone | no |  | PK |  |
| `change_user_login_id` | character varying(255) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `status_id_to` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `change_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `picklist_id` references [picklist](/tables/picklist.md) (`picklist_id`)
* `status_id, status_id_to` references [status_valid_change](/tables/status_valid_change.md) (`status_id, status_id_to`)
* `status_id_to` references [status_item](/tables/status_item.md) (`status_id`)

# Examples

```sql
SELECT * FROM "public"."picklist_status_history" LIMIT 10;
```
