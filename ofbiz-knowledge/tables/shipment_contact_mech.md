---
type: PostgreSQL Table
title: public.shipment_contact_mech
description: OFBiz shipment table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shipment_contact_mech
tags: [ofbiz, shipment]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: shipment
contains_pii: false
classified_by: rules
---

# public.shipment_contact_mech

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shipment_id` | character varying(20) | no |  | PK |  |
| `shipment_contact_mech_type_id` | character varying(20) | no |  | PK |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `shipment_id` references [shipment](/tables/shipment.md) (`shipment_id`)
* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `shipment_contact_mech_type_id` references [shipment_contact_mech_type](/tables/shipment_contact_mech_type.md) (`shipment_contact_mech_type_id`)

# Examples

```sql
SELECT * FROM "public"."shipment_contact_mech" LIMIT 10;
```
