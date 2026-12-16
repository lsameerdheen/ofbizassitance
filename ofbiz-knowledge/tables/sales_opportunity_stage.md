---
type: PostgreSQL Table
title: public.sales_opportunity_stage
description: OFBiz marketing table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/sales_opportunity_stage
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.sales_opportunity_stage

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `opportunity_stage_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `default_probability` | numeric(18,6) | yes |  |  |  |
| `sequence_num` | numeric(20,0) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [sales_opportunity](/tables/sales_opportunity.md) via `opportunity_stage_id`
* [sales_opportunity_history](/tables/sales_opportunity_history.md) via `opportunity_stage_id`

# Examples

```sql
SELECT * FROM "public"."sales_opportunity_stage" LIMIT 10;
```
