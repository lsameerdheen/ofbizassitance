---
type: PostgreSQL Table
title: public.return_header
description: OFBiz order table with 19 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/return_header
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.return_header

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `return_id` | character varying(20) | no |  | PK |  |
| `return_header_type_id` | character varying(20) | yes |  | FK |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `created_by` | character varying(255) | yes |  |  |  |
| `from_party_id` | character varying(20) | yes |  | FK |  |
| `to_party_id` | character varying(20) | yes |  | FK |  |
| `payment_method_id` | character varying(20) | yes |  | FK |  |
| `fin_account_id` | character varying(20) | yes |  | FK |  |
| `billing_account_id` | character varying(20) | yes |  | FK |  |
| `entry_date` | timestamp with time zone | yes |  |  |  |
| `origin_contact_mech_id` | character varying(20) | yes |  | FK |  |
| `destination_facility_id` | character varying(20) | yes |  | FK |  |
| `needs_inventory_receive` | character(1) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `supplier_rma_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `origin_contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `from_party_id` references [party](/tables/party.md) (`party_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `return_header_type_id` references [return_header_type](/tables/return_header_type.md) (`return_header_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `billing_account_id` references [billing_account](/tables/billing_account.md) (`billing_account_id`)
* `destination_facility_id` references [facility](/tables/facility.md) (`facility_id`)
* `fin_account_id` references [fin_account](/tables/fin_account.md) (`fin_account_id`)
* `to_party_id` references [party](/tables/party.md) (`party_id`)
* `payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)

# Referenced by

* [communication_event_return](/tables/communication_event_return.md) via `return_id`
* [return_adjustment](/tables/return_adjustment.md) via `return_id`
* [return_contact_mech](/tables/return_contact_mech.md) via `return_id`
* [return_item](/tables/return_item.md) via `return_id`
* [return_item_billing](/tables/return_item_billing.md) via `return_id`
* [return_item_shipment](/tables/return_item_shipment.md) via `return_id`
* [return_status](/tables/return_status.md) via `return_id`
* [shipment](/tables/shipment.md) via `primary_return_id`
* [tracking_code_order_return](/tables/tracking_code_order_return.md) via `return_id`

# Examples

```sql
SELECT * FROM "public"."return_header" LIMIT 10;
```
