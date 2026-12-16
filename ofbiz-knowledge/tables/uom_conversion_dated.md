---
type: PostgreSQL Table
title: public.uom_conversion_dated
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/uom_conversion_dated
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.uom_conversion_dated

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `uom_id` | character varying(20) | no |  | PK |  |
| `uom_id_to` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `conversion_factor` | double precision | yes |  |  |  |
| `custom_method_id` | character varying(20) | yes |  | FK |  |
| `decimal_scale` | numeric(20,0) | yes |  |  |  |
| `rounding_mode` | character varying(20) | yes |  |  |  |
| `purpose_enum_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `uom_id_to` references [uom](/tables/uom.md) (`uom_id`)
* `custom_method_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `purpose_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Examples

```sql
SELECT * FROM "public"."uom_conversion_dated" LIMIT 10;
```
