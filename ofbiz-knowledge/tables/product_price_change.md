---
type: PostgreSQL Table
title: public.product_price_change
description: OFBiz product table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/product_price_change
tags: [ofbiz, product]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: product
contains_pii: false
classified_by: rules
---

# public.product_price_change

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `product_price_change_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  |  |  |
| `product_price_type_id` | character varying(20) | yes |  |  |  |
| `product_price_purpose_id` | character varying(20) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  |  |  |
| `product_store_group_id` | character varying(20) | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `price` | numeric(18,2) | yes |  |  |  |
| `old_price` | numeric(18,2) | yes |  |  |  |
| `changed_date` | timestamp with time zone | yes |  |  |  |
| `changed_by_user_login` | character varying(255) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `changed_by_user_login` references [user_login](/tables/user_login.md) (`user_login_id`)

# Examples

```sql
SELECT * FROM "public"."product_price_change" LIMIT 10;
```
