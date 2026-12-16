---
type: PostgreSQL Table
title: public.subscription
description: OFBiz marketing table with 39 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/subscription
tags: [ofbiz, marketing]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: marketing
contains_pii: false
classified_by: rules
---

# public.subscription

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `subscription_id` | character varying(20) | no |  | PK |  |
| `description` | character varying(255) | yes |  |  |  |
| `subscription_resource_id` | character varying(20) | yes |  | FK |  |
| `communication_event_id` | character varying(20) | yes |  |  |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `originated_from_party_id` | character varying(20) | yes |  | FK |  |
| `originated_from_role_type_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `party_need_id` | character varying(20) | yes |  |  |  |
| `need_type_id` | character varying(20) | yes |  | FK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `product_category_id` | character varying(20) | yes |  | FK |  |
| `inventory_item_id` | character varying(20) | yes |  | FK |  |
| `subscription_type_id` | character varying(20) | yes |  | FK |  |
| `external_subscription_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `purchase_from_date` | timestamp with time zone | yes |  |  |  |
| `purchase_thru_date` | timestamp with time zone | yes |  |  |  |
| `max_life_time` | numeric(20,0) | yes |  |  |  |
| `max_life_time_uom_id` | character varying(20) | yes |  | FK |  |
| `available_time` | numeric(20,0) | yes |  |  |  |
| `available_time_uom_id` | character varying(20) | yes |  | FK |  |
| `use_count_limit` | numeric(20,0) | yes |  |  |  |
| `use_time` | numeric(20,0) | yes |  |  |  |
| `use_time_uom_id` | character varying(20) | yes |  | FK |  |
| `automatic_extend` | character(1) | yes |  |  |  |
| `cancl_autm_ext_time` | numeric(20,0) | yes |  |  |  |
| `cancl_autm_ext_time_uom_id` | character varying(20) | yes |  | FK |  |
| `grace_period_on_expiry` | numeric(20,0) | yes |  |  |  |
| `grace_period_on_expiry_uom_id` | character varying(20) | yes |  | FK |  |
| `expiration_completed_date` | timestamp with time zone | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `available_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `cancl_autm_ext_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `grace_period_on_expiry_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `max_life_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `need_type_id` references [need_type](/tables/need_type.md) (`need_type_id`)
* `originated_from_party_id` references [party](/tables/party.md) (`party_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `originated_from_role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `product_category_id` references [product_category](/tables/product_category.md) (`product_category_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `subscription_resource_id` references [subscription_resource](/tables/subscription_resource.md) (`subscription_resource_id`)
* `subscription_type_id` references [subscription_type](/tables/subscription_type.md) (`subscription_type_id`)
* `use_time_uom_id` references [uom](/tables/uom.md) (`uom_id`)

# Referenced by

* [subscription_attribute](/tables/subscription_attribute.md) via `subscription_id`
* [subscription_comm_event](/tables/subscription_comm_event.md) via `subscription_id`
* [subscription_fulfillment_piece](/tables/subscription_fulfillment_piece.md) via `subscription_id`

# Examples

```sql
SELECT * FROM "public"."subscription" LIMIT 10;
```
