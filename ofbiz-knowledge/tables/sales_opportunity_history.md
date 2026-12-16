---
type: PostgreSQL Table
title: public.sales_opportunity_history
description: OFBiz marketing table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/sales_opportunity_history
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.sales_opportunity_history

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `sales_opportunity_history_id` | character varying(20) | no |  | PK |  |
| `sales_opportunity_id` | character varying(20) | yes |  | FK |  |
| `description` | text | yes |  |  |  |
| `next_step` | text | yes |  |  |  |
| `estimated_amount` | numeric(18,2) | yes |  |  |  |
| `estimated_probability` | numeric(18,6) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `estimated_close_date` | timestamp with time zone | yes |  |  |  |
| `opportunity_stage_id` | character varying(20) | yes |  | FK |  |
| `change_note` | text | yes |  |  |  |
| `modified_by_user_login` | character varying(255) | yes |  | FK |  |
| `modified_timestamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `sales_opportunity_id` references [sales_opportunity](/tables/sales_opportunity.md) (`sales_opportunity_id`)
* `opportunity_stage_id` references [sales_opportunity_stage](/tables/sales_opportunity_stage.md) (`opportunity_stage_id`)
* `modified_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."sales_opportunity_history" LIMIT 10;
```
