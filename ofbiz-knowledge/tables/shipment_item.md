---
type: PostgreSQL Table
title: public.shipment_item
description: OFBiz shipment table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_item
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_item_seq_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `shipment_content_description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `product_id` references [product](/tables/product.md) (`product_id`)
* `shipment_id` references [shipment](/tables/shipment.md) (`shipment_id`)

# Referenced by

* [item_issuance](/tables/item_issuance.md) via `shipment_id, shipment_item_seq_id`
* [return_item_shipment](/tables/return_item_shipment.md) via `shipment_id, shipment_item_seq_id`
* [shipment_item_billing](/tables/shipment_item_billing.md) via `shipment_id, shipment_item_seq_id`
* [shipment_item_feature](/tables/shipment_item_feature.md) via `shipment_id, shipment_item_seq_id`
* [shipment_package_content](/tables/shipment_package_content.md) via `shipment_id, shipment_item_seq_id`
* [shipping_document](/tables/shipping_document.md) via `shipment_id, shipment_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."shipment_item" LIMIT 10;
```
