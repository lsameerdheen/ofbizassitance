---
type: PostgreSQL Table
title: public.sales_opportunity
description: OFBiz marketing table with 18 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/sales_opportunity
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.sales_opportunity

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `sales_opportunity_id` | character varying(20) | no |  | PK |  |
| `opportunity_name` | character varying(100) | yes |  |  |  |
| `description` | text | yes |  |  |  |
| `next_step` | text | yes |  |  |  |
| `next_step_date` | timestamp with time zone | yes |  |  |  |
| `estimated_amount` | numeric(18,2) | yes |  |  |  |
| `estimated_probability` | numeric(18,6) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `marketing_campaign_id` | character varying(20) | yes |  | FK |  |
| `data_source_id` | character varying(20) | yes |  | FK |  |
| `estimated_close_date` | timestamp with time zone | yes |  |  |  |
| `opportunity_stage_id` | character varying(20) | yes |  | FK |  |
| `type_enum_id` | character varying(20) | yes |  | FK |  |
| `created_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `data_source_id` references [data_source](/tables/data_source.md) (`data_source_id`)
* `marketing_campaign_id` references [marketing_campaign](/tables/marketing_campaign.md) (`marketing_campaign_id`)
* `opportunity_stage_id` references [sales_opportunity_stage](/tables/sales_opportunity_stage.md) (`opportunity_stage_id`)
* `type_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `created_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)

# Referenced by

* [invoice_item](/tables/invoice_item.md) via `sales_opportunity_id`
* [order_item](/tables/order_item.md) via `sales_opportunity_id`
* [sales_opportunity_competitor](/tables/sales_opportunity_competitor.md) via `sales_opportunity_id`
* [sales_opportunity_history](/tables/sales_opportunity_history.md) via `sales_opportunity_id`
* [sales_opportunity_quote](/tables/sales_opportunity_quote.md) via `sales_opportunity_id`
* [sales_opportunity_role](/tables/sales_opportunity_role.md) via `sales_opportunity_id`
* [sales_opportunity_trck_code](/tables/sales_opportunity_trck_code.md) via `sales_opportunity_id`
* [sales_opportunity_work_effort](/tables/sales_opportunity_work_effort.md) via `sales_opportunity_id`

# Examples

```sql
SELECT * FROM "public"."sales_opportunity" LIMIT 10;
```
