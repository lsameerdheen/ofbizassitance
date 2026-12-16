---
type: PostgreSQL Table
title: public.product_average_cost
description: OFBiz product table with 11 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_average_cost
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_average_cost

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_average_cost_type_id` | character varying(20) | no |  | PK |  |
| `organization_party_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | no |  | PK |  |
| `facility_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `average_cost` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `organization_party_id` references [party](/tables/party.md) (`party_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `product_average_cost_type_id` references [product_average_cost_type](/tables/product_average_cost_type.md) (`product_average_cost_type_id`)

# Examples

```sql
SELECT * FROM "public"."product_average_cost" LIMIT 10;
```
