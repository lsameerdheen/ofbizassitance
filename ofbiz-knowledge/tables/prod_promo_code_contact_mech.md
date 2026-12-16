---
type: PostgreSQL Table
title: public.prod_promo_code_contact_mech
description: OFBiz other table with 6 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/prod_promo_code_contact_mech
tags: [ofbiz, other]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: other
contains_pii: false
classified_by: rules
---

# public.prod_promo_code_contact_mech

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_promo_code_id` | character varying(20) | no |  | PK |  |
| `contact_mech_id` | character varying(20) | no |  | PK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `contact_mech_id` references [contact_mech](/tables/contact_mech.md) (`contact_mech_id`)
* `product_promo_code_id` references [product_promo_code](/tables/product_promo_code.md) (`product_promo_code_id`)

# Examples

```sql
SELECT * FROM "public"."prod_promo_code_contact_mech" LIMIT 10;
```
