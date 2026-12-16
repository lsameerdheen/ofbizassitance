---
type: PostgreSQL Table
title: public.pay_pal_payment_method
description: OFBiz other table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/pay_pal_payment_method
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.pay_pal_payment_method

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `payment_method_id` | character varying(20) | no |  | PK |  |
| `payer_id` | character varying(20) | yes |  |  |  |
| `payer_status` | character varying(60) | yes |  |  |  |
| `avs_addr` | character(1) | yes |  |  |  |
| `avs_zip` | character(1) | yes |  |  |  |
| `correlation_id` | character varying(20) | yes |  |  |  |
| `contact_mech_id` | character varying(20) | yes |  | FK |  |
| `transaction_id` | character varying(60) | yes |  |  |  |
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
SELECT * FROM "public"."pay_pal_payment_method" LIMIT 10;
```
