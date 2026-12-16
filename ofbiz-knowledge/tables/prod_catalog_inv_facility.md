---
type: PostgreSQL Table
title: public.prod_catalog_inv_facility
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/prod_catalog_inv_facility
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.prod_catalog_inv_facility

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `prod_catalog_id` | character varying(20) | no |  | PK |  |
| `facility_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `prod_catalog_id` references [prod_catalog](/tables/prod_catalog.md) (`prod_catalog_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)

# Examples

```sql
SELECT * FROM "public"."prod_catalog_inv_facility" LIMIT 10;
```
