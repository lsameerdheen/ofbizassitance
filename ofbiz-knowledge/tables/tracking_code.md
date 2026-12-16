---
type: PostgreSQL Table
title: public.tracking_code
description: OFBiz marketing table with 23 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/tracking_code
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.tracking_code

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `tracking_code_id` | character varying(20) | no |  | PK |  |
| `tracking_code_type_id` | character varying(20) | yes |  | FK |  |
| `marketing_campaign_id` | character varying(20) | yes |  | FK |  |
| `redirect_url` | character varying(2000) | yes |  |  |  |
| `override_logo` | character varying(2000) | yes |  |  |  |
| `override_css` | character varying(2000) | yes |  |  |  |
| `prod_catalog_id` | character varying(20) | yes |  |  |  |
| `comments` | character varying(255) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `trackable_lifetime` | numeric(20,0) | yes |  |  |  |
| `billable_lifetime` | numeric(20,0) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `group_id` | character varying(20) | yes |  |  |  |
| `subgroup_id` | character varying(20) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `marketing_campaign_id` references [marketing_campaign](/tables/marketing_campaign.md) (`marketing_campaign_id`)
* `tracking_code_type_id` references [tracking_code_type](/tables/tracking_code_type.md) (`tracking_code_type_id`)

# Referenced by

* [tracking_code_order](/tables/tracking_code_order.md) via `tracking_code_id`
* [tracking_code_order_return](/tables/tracking_code_order_return.md) via `tracking_code_id`
* [tracking_code_visit](/tables/tracking_code_visit.md) via `tracking_code_id`

# Examples

```sql
SELECT * FROM "public"."tracking_code" LIMIT 10;
```
