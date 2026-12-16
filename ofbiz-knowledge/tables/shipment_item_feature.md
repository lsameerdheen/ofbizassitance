---
type: PostgreSQL Table
title: public.shipment_item_feature
description: OFBiz shipment table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_item_feature
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_item_feature

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_item_seq_id` | character varying(20) | no |  | PK |  |
| `product_feature_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `shipment_id, shipment_item_seq_id` references [shipment_item](/tables/shipment_item.md) (`shipment_id, shipment_item_seq_id`)

# Examples

```sql
SELECT * FROM "public"."shipment_item_feature" LIMIT 10;
```
