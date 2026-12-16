---
type: PostgreSQL Table
title: public.tracking_code_type
description: OFBiz marketing table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tracking_code_type
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.tracking_code_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `tracking_code_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [tracking_code](/tables/tracking_code.md) via `tracking_code_type_id`
* [tracking_code_order](/tables/tracking_code_order.md) via `tracking_code_type_id`
* [tracking_code_order_return](/tables/tracking_code_order_return.md) via `tracking_code_type_id`

# Examples

```sql
SELECT * FROM "public"."tracking_code_type" LIMIT 10;
```
