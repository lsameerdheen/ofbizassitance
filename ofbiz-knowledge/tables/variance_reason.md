---
type: PostgreSQL Table
title: public.variance_reason
description: OFBiz facility_inventory table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/variance_reason
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.variance_reason

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `variance_reason_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [inventory_item_variance](/tables/inventory_item_variance.md) via `variance_reason_id`
* [variance_reason_gl_account](/tables/variance_reason_gl_account.md) via `variance_reason_id`

# Examples

```sql
SELECT * FROM "public"."variance_reason" LIMIT 10;
```
