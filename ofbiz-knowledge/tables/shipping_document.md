---
type: PostgreSQL Table
title: public.shipping_document
description: OFBiz other table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipping_document
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.shipping_document

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `document_id` | character varying(20) | no |  | PK |  |
| `shipment_id` | character varying(20) | yes |  | FK |  |
| `shipment_item_seq_id` | character varying(20) | yes |  | FK |  |
| `shipment_package_seq_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `document_id` references [document](/tables/document.md) (`document_id`)
* `shipment_id, shipment_package_seq_id` references [shipment_package](/tables/shipment_package.md) (`shipment_id, shipment_package_seq_id`)
* `shipment_id, shipment_item_seq_id` references [shipment_item](/tables/shipment_item.md) (`shipment_id, shipment_item_seq_id`)

# Examples

```sql
SELECT * FROM "public"."shipping_document" LIMIT 10;
```
