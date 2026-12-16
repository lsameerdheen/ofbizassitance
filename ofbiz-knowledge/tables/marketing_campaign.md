---
type: PostgreSQL Table
title: public.marketing_campaign
description: OFBiz marketing table with 23 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/marketing_campaign
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.marketing_campaign

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `marketing_campaign_id` | character varying(20) | no |  | PK |  |
| `parent_campaign_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `campaign_name` | character varying(100) | yes |  |  |  |
| `campaign_summary` | text | yes |  |  |  |
| `budgeted_cost` | numeric(18,2) | yes |  |  |  |
| `actual_cost` | numeric(18,2) | yes |  |  |  |
| `estimated_cost` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `is_active` | character(1) | yes |  |  |  |
| `converted_leads` | character varying(20) | yes |  |  |  |
| `expected_response_percent` | double precision | yes |  |  |  |
| `expected_revenue` | numeric(18,2) | yes |  |  |  |
| `num_sent` | numeric(20,0) | yes |  |  |  |
| `start_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `parent_campaign_id` references [marketing_campaign](/tables/marketing_campaign.md) (`marketing_campaign_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [contact_list](/tables/contact_list.md) via `marketing_campaign_id`
* [marketing_campaign](/tables/marketing_campaign.md) via `parent_campaign_id`
* [marketing_campaign_note](/tables/marketing_campaign_note.md) via `marketing_campaign_id`
* [marketing_campaign_price](/tables/marketing_campaign_price.md) via `marketing_campaign_id`
* [marketing_campaign_promo](/tables/marketing_campaign_promo.md) via `marketing_campaign_id`
* [marketing_campaign_role](/tables/marketing_campaign_role.md) via `marketing_campaign_id`
* [sales_opportunity](/tables/sales_opportunity.md) via `marketing_campaign_id`
* [tracking_code](/tables/tracking_code.md) via `marketing_campaign_id`

# Examples

```sql
SELECT * FROM "public"."marketing_campaign" LIMIT 10;
```
