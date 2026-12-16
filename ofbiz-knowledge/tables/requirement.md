---
type: PostgreSQL Table
title: public.requirement
description: OFBiz order table with 23 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/requirement
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.requirement

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `requirement_id` | character varying(20) | no |  | PK |  |
| `requirement_type_id` | character varying(20) | yes |  | FK |  |
| `facility_id` | character varying(20) | yes |  | FK |  |
| `deliverable_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `requirement_start_date` | timestamp with time zone | yes |  |  |  |
| `required_by_date` | timestamp with time zone | yes |  |  |  |
| `estimated_budget` | numeric(18,2) | yes |  |  |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `use_case` | text | yes |  |  |  |
| `reason` | character varying(255) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `facility_id_to` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `deliverable_id` references [deliverable](/tables/deliverable.md) (`deliverable_id`)
* `facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `requirement_type_id` references [requirement_type](/tables/requirement_type.md) (`requirement_type_id`)

# Referenced by

* [desired_feature](/tables/desired_feature.md) via `requirement_id`
* [order_requirement_commitment](/tables/order_requirement_commitment.md) via `requirement_id`
* [requirement_attribute](/tables/requirement_attribute.md) via `requirement_id`
* [requirement_budget_allocation](/tables/requirement_budget_allocation.md) via `requirement_id`
* [requirement_cust_request](/tables/requirement_cust_request.md) via `requirement_id`
* [requirement_role](/tables/requirement_role.md) via `requirement_id`
* [requirement_status](/tables/requirement_status.md) via `requirement_id`
* [work_requirement_fulfillment](/tables/work_requirement_fulfillment.md) via `requirement_id`

# Examples

```sql
SELECT * FROM "public"."requirement" LIMIT 10;
```
