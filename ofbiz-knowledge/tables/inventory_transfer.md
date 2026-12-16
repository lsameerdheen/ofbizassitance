---
type: PostgreSQL Table
title: public.inventory_transfer
description: OFBiz facility_inventory table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/inventory_transfer
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.inventory_transfer

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `inventory_transfer_id` | character varying(20) | no |  | PK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `inventory_item_id` | character varying(20) | yes |  | FK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `location_seq_id` | character varying(20) | yes |  |  |  |
| `container_id` | character varying(20) | yes |  | FK |  |
| `facility_id_to` | character varying(20) | yes |  | FK |  |
| `location_seq_id_to` | character varying(20) | yes |  |  |  |
| `container_id_to` | character varying(20) | yes |  | FK |  |
| `item_issuance_id` | character varying(20) | yes |  | FK |  |
| `send_date` | timestamp with time zone | yes |  |  |  |
| `receive_date` | timestamp with time zone | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `container_id` references [container](/tables/container.md) (`container_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `item_issuance_id` references [item_issuance](/tables/item_issuance.md) (`item_issuance_id`)
* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `container_id_to` references [container](/tables/container.md) (`container_id`)
* `facility_id_to` references [facility](/tables/facility.md) (`facility_id`)

# Examples

```sql
SELECT * FROM "public"."inventory_transfer" LIMIT 10;
```
