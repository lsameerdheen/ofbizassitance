---
type: PostgreSQL Table
title: public.telecom_method_type
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/telecom_method_type
tags: [ofbiz, other, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: true
classified_by: rules
---

# public.telecom_method_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `telecom_method_type_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [product_store_telecom_setting](/tables/product_store_telecom_setting.md) via `telecom_method_type_id`

# Examples

```sql
SELECT * FROM "public"."telecom_method_type" LIMIT 10;
```
