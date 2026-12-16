---
type: PostgreSQL Table
title: public.shipment_package_content
description: OFBiz shipment table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_package_content
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_package_content

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_package_seq_id` | character varying(20) | no |  | PK |  |
| `shipment_item_seq_id` | character varying(20) | no |  | PK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `sub_product_id` | character varying(20) | yes |  | FK |  |
| `sub_product_quantity` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `sub_product_id` references [product](/tables/product.md) (`product_id`)
* `shipment_id, shipment_item_seq_id` references [shipment_item](/tables/shipment_item.md) (`shipment_id, shipment_item_seq_id`)
* `shipment_id, shipment_package_seq_id` references [shipment_package](/tables/shipment_package.md) (`shipment_id, shipment_package_seq_id`)

# Examples

```sql
SELECT * FROM "public"."shipment_package_content" LIMIT 10;
```
