---
type: PostgreSQL Table
title: public.product_price_rule
description: OFBiz product table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_price_rule
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_price_rule

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_price_rule_id` | character varying(20) | no |  | PK |  |
| `rule_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `is_sale` | character(1) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [marketing_campaign_price](/tables/marketing_campaign_price.md) via `product_price_rule_id`
* [product_price_action](/tables/product_price_action.md) via `product_price_rule_id`
* [product_price_cond](/tables/product_price_cond.md) via `product_price_rule_id`

# Examples

```sql
SELECT * FROM "public"."product_price_rule" LIMIT 10;
```
