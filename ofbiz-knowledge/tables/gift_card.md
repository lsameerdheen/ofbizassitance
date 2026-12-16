---
type: PostgreSQL Table
title: public.gift_card
description: OFBiz accounting table with 9 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gift_card
tags: [ofbiz, accounting, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: true
classified_by: rules
---

# public.gift_card

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_method_id` | character varying(20) | no |  | PK |  |
| `card_number` | character varying(255) | yes |  |  |  |
| `pin_number` | character varying(255) | yes |  |  |  |
| `expire_date` | character varying(7) | yes |  |  |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `contact_mech_id` references [postal_address](/tables/postal_address.md) (`contact_mech_id`)
* `payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)

# Examples

```sql
SELECT * FROM "public"."gift_card" LIMIT 10;
```
