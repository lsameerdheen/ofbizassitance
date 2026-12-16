---
type: PostgreSQL Table
title: public.contact_mech
description: OFBiz party table with 7 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/contact_mech
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.contact_mech

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `contact_mech_type_id` | character varying(20) | yes |  | FK |  |
| `info_string` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_type_id` references [contact_mech_type](/tables/contact_mech_type.md) (`contact_mech_type_id`)

# Referenced by

* [billing_account](/tables/billing_account.md) via `contact_mech_id`
* [check_account](/tables/check_account.md) via `contact_mech_id`
* [communication_event](/tables/communication_event.md) via `contact_mech_id_from`
* [communication_event](/tables/communication_event.md) via `contact_mech_id_to`
* [communication_event_role](/tables/communication_event_role.md) via `contact_mech_id`
* [contact_list_comm_status](/tables/contact_list_comm_status.md) via `contact_mech_id`
* [contact_list_party](/tables/contact_list_party.md) via `preferred_contact_mech_id`
* [contact_mech_attribute](/tables/contact_mech_attribute.md) via `contact_mech_id`
* [contact_mech_link](/tables/contact_mech_link.md) via `contact_mech_id_from`
* [contact_mech_link](/tables/contact_mech_link.md) via `contact_mech_id_to`
* [credit_card](/tables/credit_card.md) via `contact_mech_id`
* [cust_request](/tables/cust_request.md) via `fulfill_contact_mech_id`
* [eft_account](/tables/eft_account.md) via `contact_mech_id`
* [facility_contact_mech](/tables/facility_contact_mech.md) via `contact_mech_id`
* [facility_contact_mech_purpose](/tables/facility_contact_mech_purpose.md) via `contact_mech_id`
* [ftp_address](/tables/ftp_address.md) via `contact_mech_id`
* [gift_card](/tables/gift_card.md) via `contact_mech_id`
* [invoice](/tables/invoice.md) via `contact_mech_id`
* [invoice_contact_mech](/tables/invoice_contact_mech.md) via `contact_mech_id`
* [order_contact_mech](/tables/order_contact_mech.md) via `contact_mech_id`
* [order_item_contact_mech](/tables/order_item_contact_mech.md) via `contact_mech_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `contact_mech_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `telecom_contact_mech_id`
* [party_contact_mech](/tables/party_contact_mech.md) via `contact_mech_id`
* [party_contact_mech_purpose](/tables/party_contact_mech_purpose.md) via `contact_mech_id`
* [pay_pal_payment_method](/tables/pay_pal_payment_method.md) via `contact_mech_id`
* [postal_address](/tables/postal_address.md) via `contact_mech_id`
* [prod_promo_code_contact_mech](/tables/prod_promo_code_contact_mech.md) via `contact_mech_id`
* [responding_party](/tables/responding_party.md) via `contact_mech_id`
* [return_contact_mech](/tables/return_contact_mech.md) via `contact_mech_id`
* [return_header](/tables/return_header.md) via `origin_contact_mech_id`
* [shipment_contact_mech](/tables/shipment_contact_mech.md) via `contact_mech_id`
* [shopping_list](/tables/shopping_list.md) via `contact_mech_id`
* [subscription](/tables/subscription.md) via `contact_mech_id`
* [telecom_number](/tables/telecom_number.md) via `contact_mech_id`
* [work_effort_contact_mech_new](/tables/work_effort_contact_mech_new.md) via `contact_mech_id`
* [work_effort_event_reminder](/tables/work_effort_event_reminder.md) via `contact_mech_id`

# Examples

```sql
SELECT * FROM "public"."contact_mech" LIMIT 10;
```
