---
type: PostgreSQL Table
title: public.reorder_guideline
description: OFBiz other table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/reorder_guideline
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.reorder_guideline

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `reorder_guideline_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  |  |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `geo_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `reorder_quantity` | numeric(18,6) | yes |  |  |  |
| `reorder_level` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `geo_id` references [geo](/tables/geo.md) (`geo_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)

# Examples

```sql
SELECT * FROM "public"."reorder_guideline" LIMIT 10;
```
