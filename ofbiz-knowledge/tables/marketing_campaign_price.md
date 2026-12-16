---
type: PostgreSQL Table
title: public.marketing_campaign_price
description: OFBiz marketing table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/marketing_campaign_price
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.marketing_campaign_price

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `marketing_campaign_id` | character varying(20) | no |  | PK |  |
| `product_price_rule_id` | character varying(20) | no |  | PK |  |
| `from_date` | timestamp with time zone | no |  | PK |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `marketing_campaign_id` references [marketing_campaign](/tables/marketing_campaign.md) (`marketing_campaign_id`)
* `product_price_rule_id` references [product_price_rule](/tables/product_price_rule.md) (`product_price_rule_id`)

# Examples

```sql
SELECT * FROM "public"."marketing_campaign_price" LIMIT 10;
```
