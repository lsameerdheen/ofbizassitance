---
type: PostgreSQL Table
title: public.system_property
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/system_property
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 69
---

# public.system_property

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `system_resource_id` | character varying(60) | no |  | PK |  |
| `system_property_id` | character varying(60) | no |  | PK |  |
| `system_property_value` | character varying(255) | yes |  |  |  |
| `system_property_lookup` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_rotated_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Examples

```sql
SELECT * FROM "public"."system_property" LIMIT 10;
```
