---
type: PostgreSQL Table
title: public.gl_account_type
description: OFBiz accounting table with 8 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account_type
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
row_estimate: 60
---

# public.gl_account_type

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_type_id` | character varying(20) | no |  | PK |  |
| `parent_type_id` | character varying(20) | yes |  | FK |  |
| `has_table` | character(1) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `parent_type_id` references [gl_account_type](/tables/gl_account_type.md) (`gl_account_type_id`)

# Referenced by

* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `gl_account_type_id`
* [cost_component_calc](/tables/cost_component_calc.md) via `cost_gl_account_type_id`
* [cost_component_calc](/tables/cost_component_calc.md) via `offsetting_gl_account_type_id`
* [gl_account](/tables/gl_account.md) via `gl_account_type_id`
* [gl_account_type](/tables/gl_account_type.md) via `parent_type_id`
* [gl_account_type_default](/tables/gl_account_type_default.md) via `gl_account_type_id`
* [party_gl_account](/tables/party_gl_account.md) via `gl_account_type_id`
* [payment_gl_account_type_map](/tables/payment_gl_account_type_map.md) via `gl_account_type_id`
* [product_category_gl_account](/tables/product_category_gl_account.md) via `gl_account_type_id`
* [product_gl_account](/tables/product_gl_account.md) via `gl_account_type_id`

# Examples

```sql
SELECT * FROM "public"."gl_account_type" LIMIT 10;
```
