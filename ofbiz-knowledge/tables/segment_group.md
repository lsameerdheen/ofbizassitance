---
type: PostgreSQL Table
title: public.segment_group
description: OFBiz marketing table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/segment_group
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.segment_group

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `segment_group_id` | character varying(20) | no |  | PK |  |
| `segment_group_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `segment_group_type_id` references [segment_group_type](/tables/segment_group_type.md) (`segment_group_type_id`)

# Referenced by

* [segment_group_classification](/tables/segment_group_classification.md) via `segment_group_id`
* [segment_group_geo](/tables/segment_group_geo.md) via `segment_group_id`
* [segment_group_role](/tables/segment_group_role.md) via `segment_group_id`

# Examples

```sql
SELECT * FROM "public"."segment_group" LIMIT 10;
```
