---
type: PostgreSQL Table
title: public.shipment_receipt_role
description: OFBiz shipment table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_receipt_role
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_receipt_role

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `receipt_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | no |  | PK |  |
| `role_type_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id, role_type_id` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `receipt_id` references [shipment_receipt](/tables/shipment_receipt.md) (`receipt_id`)

# Examples

```sql
SELECT * FROM "public"."shipment_receipt_role" LIMIT 10;
```
