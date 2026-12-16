---
type: PostgreSQL Table
title: public.sales_opportunity_trck_code
description: OFBiz marketing table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/sales_opportunity_trck_code
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.sales_opportunity_trck_code

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `sales_opportunity_id` | character varying(20) | no |  | PK |  |
| `tracking_code_id` | character varying(20) | no |  | PK |  |
| `received_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `sales_opportunity_id` references [sales_opportunity](/tables/sales_opportunity.md) (`sales_opportunity_id`)

# Examples

```sql
SELECT * FROM "public"."sales_opportunity_trck_code" LIMIT 10;
```
