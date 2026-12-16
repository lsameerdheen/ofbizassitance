---
type: PostgreSQL Table
title: public.product_store_vendor_payment
description: OFBiz product table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_store_vendor_payment
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_store_vendor_payment

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_store_id` | character varying(20) | no |  | PK |  |
| `vendor_party_id` | character varying(20) | no |  | PK |  |
| `payment_method_type_id` | character varying(20) | no |  | PK |  |
| `credit_card_enum_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `credit_card_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `payment_method_type_id` references [payment_method_type](/tables/payment_method_type.md) (`payment_method_type_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `vendor_party_id` references [party](/tables/party.md) (`party_id`)

# Examples

```sql
SELECT * FROM "public"."product_store_vendor_payment" LIMIT 10;
```
