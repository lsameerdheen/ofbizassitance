---
type: PostgreSQL Table
title: public.uom_conversion
description: OFBiz other table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/uom_conversion
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
row_estimate: 124
---

# public.uom_conversion

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `uom_id` | character varying(20) | no |  | PK |  |
| `uom_id_to` | character varying(20) | no |  | PK |  |
| `conversion_factor` | double precision | yes |  |  |  |
| `custom_method_id` | character varying(20) | yes |  | FK |  |
| `decimal_scale` | numeric(20,0) | yes |  |  |  |
| `rounding_mode` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `uom_id_to` references [uom](/tables/uom.md) (`uom_id`)
* `custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)

# Examples

```sql
SELECT * FROM "public"."uom_conversion" LIMIT 10;
```
