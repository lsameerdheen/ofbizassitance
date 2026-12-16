---
type: PostgreSQL Table
title: public.product_facility_assoc
description: OFBiz facility_inventory table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_facility_assoc
tags: [ofbiz, facility_inventory]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: facility_inventory
contains_pii: false
classified_by: rules
---

# public.product_facility_assoc

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_id` | character varying(20) | no |  | PK |  |
| `facility_id` | character varying(20) | no |  | PK |  |
| `facility_id_to` | character varying(20) | no |  | PK |  |
| `facility_assoc_type_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `transit_time` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `facility_id_to` references [facility](/tables/facility.md) (`facility_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `facility_assoc_type_id` references [facility_assoc_type](/tables/facility_assoc_type.md) (`facility_assoc_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_facility_assoc" LIMIT 10;
```
