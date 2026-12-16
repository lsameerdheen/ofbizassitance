---
type: PostgreSQL Table
title: public.lot
description: OFBiz facility_inventory table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/lot
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.lot

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `lot_id` | character varying(20) | no |  | PK |  |
| `creation_date` | timestamp with time zone | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `expiration_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [inventory_item](/tables/inventory_item.md) via `lot_id`

# Examples

```sql
SELECT * FROM "public"."lot" LIMIT 10;
```
