---
type: PostgreSQL Table
title: public.shopping_list
description: OFBiz order table with 24 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/shopping_list
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.shopping_list

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `shopping_list_id` | character varying(20) | no |  | PK |  |
| `shopping_list_type_id` | character varying(20) | yes |  | FK |  |
| `parent_shopping_list_id` | character varying(20) | yes |  | FK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `visitor_id` | character varying(20) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `list_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `is_public` | character(1) | yes |  |  |  |
| `is_active` | character(1) | yes |  |  |  |
| `currency_uom` | character varying(20) | yes |  |  |  |
| `shipment_method_type_id` | character varying(20) | yes |  | FK |  |
| `carrier_party_id` | character varying(20) | yes |  | FK |  |
| `carrier_role_type_id` | character varying(20) | yes |  | FK |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `payment_method_id` | character varying(20) | yes |  | FK |  |
| `recurrence_info_id` | character varying(20) | yes |  | FK |  |
| `last_ordered_date` | timestamp with time zone | yes |  |  |  |
| `last_admin_modified` | timestamp with time zone | yes |  |  |  |
| `product_promo_code_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `shipment_method_type_id, carrier_party_id, carrier_role_type_id` references [carrier_shipment_method](/tables/carrier_shipment_method.md) (`shipment_method_type_id, party_id, role_type_id`)
* `parent_shopping_list_id` references [shopping_list](/tables/shopping_list.md) (`shopping_list_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `product_promo_code_id` references [product_promo_code](/tables/product_promo_code.md) (`product_promo_code_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)
* `recurrence_info_id` references [recurrence_info](/tables/recurrence_info.md) (`recurrence_info_id`)
* `shopping_list_type_id` references [shopping_list_type](/tables/shopping_list_type.md) (`shopping_list_type_id`)

# Referenced by

* [order_header](/tables/order_header.md) via `auto_order_shopping_list_id`
* [shopping_list](/tables/shopping_list.md) via `parent_shopping_list_id`
* [shopping_list_item](/tables/shopping_list_item.md) via `shopping_list_id`
* [shopping_list_item_survey](/tables/shopping_list_item_survey.md) via `shopping_list_id`
* [shopping_list_work_effort](/tables/shopping_list_work_effort.md) via `shopping_list_id`

# Examples

```sql
SELECT * FROM "public"."shopping_list" LIMIT 10;
```
