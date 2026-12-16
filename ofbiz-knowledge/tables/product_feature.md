---
type: PostgreSQL Table
title: public.product_feature
description: OFBiz product table with 14 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_feature
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
row_estimate: 76
---

# public.product_feature

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_feature_id` | character varying(20) | no |  | PK |  |
| `product_feature_type_id` | character varying(20) | yes |  | FK |  |
| `product_feature_category_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `uom_id` | character varying(20) | yes |  | FK |  |
| `number_specified` | numeric(18,6) | yes |  |  |  |
| `default_amount` | numeric(18,2) | yes |  |  |  |
| `default_sequence_num` | numeric(20,0) | yes |  |  |  |
| `abbrev` | character varying(20) | yes |  |  |  |
| `id_code` | character varying(60) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_feature_category_id` references [product_feature_category](/tables/product_feature_category.md) (`product_feature_category_id`)
* `product_feature_type_id` references [product_feature_type](/tables/product_feature_type.md) (`product_feature_type_id`)
* `uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [cost_component](/tables/cost_component.md) via `product_feature_id`
* [desired_feature](/tables/desired_feature.md) via `product_feature_id`
* [invoice_item](/tables/invoice_item.md) via `product_feature_id`
* [product_feature_appl](/tables/product_feature_appl.md) via `product_feature_id`
* [product_feature_appl_attr](/tables/product_feature_appl_attr.md) via `product_feature_id`
* [product_feature_data_resource](/tables/product_feature_data_resource.md) via `product_feature_id`
* [product_feature_group_appl](/tables/product_feature_group_appl.md) via `product_feature_id`
* [product_feature_iactn](/tables/product_feature_iactn.md) via `product_feature_id_to`
* [product_feature_iactn](/tables/product_feature_iactn.md) via `product_feature_id`
* [product_manufacturing_rule](/tables/product_manufacturing_rule.md) via `product_feature`
* [quote_item](/tables/quote_item.md) via `product_feature_id`
* [shipment_item_feature](/tables/shipment_item_feature.md) via `product_feature_id`
* [supplier_product_feature](/tables/supplier_product_feature.md) via `product_feature_id`

# Examples

```sql
SELECT * FROM "public"."product_feature" LIMIT 10;
```
