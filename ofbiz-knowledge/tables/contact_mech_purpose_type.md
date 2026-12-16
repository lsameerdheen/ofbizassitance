---
type: PostgreSQL Table
title: public.contact_mech_purpose_type
description: OFBiz party table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/contact_mech_purpose_type
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.contact_mech_purpose_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_mech_purpose_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  |  |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Referenced by

* [contact_mech_type_purpose](/tables/contact_mech_type_purpose.md) via `contact_mech_purpose_type_id`
* [facility_contact_mech_purpose](/tables/facility_contact_mech_purpose.md) via `contact_mech_purpose_type_id`
* [invoice_contact_mech](/tables/invoice_contact_mech.md) via `contact_mech_purpose_type_id`
* [order_contact_mech](/tables/order_contact_mech.md) via `contact_mech_purpose_type_id`
* [order_item_contact_mech](/tables/order_item_contact_mech.md) via `contact_mech_purpose_type_id`
* [party_contact_mech_purpose](/tables/party_contact_mech_purpose.md) via `contact_mech_purpose_type_id`
* [return_contact_mech](/tables/return_contact_mech.md) via `contact_mech_purpose_type_id`

# Examples

```sql
SELECT * FROM "public"."contact_mech_purpose_type" LIMIT 10;
```
