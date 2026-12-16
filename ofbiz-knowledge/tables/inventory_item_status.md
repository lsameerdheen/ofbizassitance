---
type: PostgreSQL Table
title: public.inventory_item_status
description: OFBiz facility_inventory table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_item_status
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_item_status

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_item_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | no |  | PK |  |
| `status_datetime` | timestamp with time zone | no |  | PK |  |
| `status_end_datetime` | timestamp with time zone | yes |  |  |  |
| `change_by_user_login_id` | character varying(255) | yes |  | FK |  |
| `owner_party_id` | character varying(20) | yes |  |  |  |
| `product_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `change_by_user_login_id` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."inventory_item_status" LIMIT 10;
```
