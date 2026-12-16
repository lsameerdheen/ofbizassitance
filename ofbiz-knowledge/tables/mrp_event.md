---
type: PostgreSQL Table
title: public.mrp_event
description: OFBiz other table with 13 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/mrp_event
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.mrp_event

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `mrp_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `event_date` | timestamp with time zone | no |  | PK |  |
| `mrp_event_type_id` | character varying(20) | no |  | PK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `quantity` | double precision | yes |  |  |  |
| `event_name` | text | yes |  |  |  |
| `is_late` | character(1) | yes |  |  |  |
| `facility_id_to` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `mrp_event_type_id` references [mrp_event_type](/tables/mrp_event_type.md) (`mrp_event_type_id`)

# Examples

```sql
SELECT * FROM "public"."mrp_event" LIMIT 10;
```
