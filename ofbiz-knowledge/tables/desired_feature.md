---
type: PostgreSQL Table
title: public.desired_feature
description: OFBiz other table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/desired_feature
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.desired_feature

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `desired_feature_id` | character varying(20) | no |  | PK |  |
| `requirement_id` | character varying(20) | no |  | PK |  |
| `product_feature_id` | character varying(20) | yes |  | FK |  |
| `optional_ind` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `requirement_id` references [requirement](/tables/requirement.md) (`requirement_id`)

# Examples

```sql
SELECT * FROM "public"."desired_feature" LIMIT 10;
```
