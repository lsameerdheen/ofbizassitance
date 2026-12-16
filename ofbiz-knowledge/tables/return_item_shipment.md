---
type: PostgreSQL Table
title: public.return_item_shipment
description: OFBiz order table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/return_item_shipment
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.return_item_shipment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `return_id` | character varying(20) | no |  | PK |  |
| `return_item_seq_id` | character varying(20) | no |  | PK |  |
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_item_seq_id` | character varying(20) | no |  | PK |  |
| `quantity` | numeric(18,6) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `return_id` references [return_header](/tables/return_header.md) (`return_id`)
* `return_id, return_item_seq_id` references [return_item](/tables/return_item.md) (`return_id, return_item_seq_id`)
* `shipment_id, shipment_item_seq_id` references [shipment_item](/tables/shipment_item.md) (`shipment_id, shipment_item_seq_id`)
* `shipment_id` references [shipment](/tables/shipment.md) (`shipment_id`)

# Examples

```sql
SELECT * FROM "public"."return_item_shipment" LIMIT 10;
```
