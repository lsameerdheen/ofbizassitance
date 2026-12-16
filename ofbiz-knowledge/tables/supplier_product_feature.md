---
type: PostgreSQL Table
title: public.supplier_product_feature
description: OFBiz product table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/supplier_product_feature
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.supplier_product_feature

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `product_feature_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(100) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `id_code` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_feature_id` references [product_feature](/tables/product_feature.md) (`product_feature_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Examples

```sql
SELECT * FROM "public"."supplier_product_feature" LIMIT 10;
```
