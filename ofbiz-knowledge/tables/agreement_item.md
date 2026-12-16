---
type: PostgreSQL Table
title: public.agreement_item
description: OFBiz order table with 10 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/agreement_item
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.agreement_item

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `agreement_id` | character varying(20) | no |  | PK |  |
| `agreement_item_seq_id` | character varying(20) | no |  | PK |  |
| `agreement_item_type_id` | character varying(20) | yes |  | FK |  |
| `currency_uom_id` | character varying(20) | yes |  |  |  |
| `agreement_text` | text | yes |  |  |  |
| `agreement_image` | bytea | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `agreement_id` references [agreement](/tables/agreement.md) (`agreement_id`)
* `agreement_item_type_id` references [agreement_item_type](/tables/agreement_item_type.md) (`agreement_item_type_id`)

# Referenced by

* [addendum](/tables/addendum.md) via `agreement_id, agreement_item_seq_id`
* [agreement_employment_appl](/tables/agreement_employment_appl.md) via `agreement_id, agreement_item_seq_id`
* [agreement_facility_appl](/tables/agreement_facility_appl.md) via `agreement_id, agreement_item_seq_id`
* [agreement_geographical_applic](/tables/agreement_geographical_applic.md) via `agreement_id, agreement_item_seq_id`
* [agreement_item_attribute](/tables/agreement_item_attribute.md) via `agreement_id, agreement_item_seq_id`
* [agreement_product_appl](/tables/agreement_product_appl.md) via `agreement_id, agreement_item_seq_id`
* [agreement_promo_appl](/tables/agreement_promo_appl.md) via `agreement_id, agreement_item_seq_id`
* [agreement_term](/tables/agreement_term.md) via `agreement_id, agreement_item_seq_id`
* [supplier_product](/tables/supplier_product.md) via `agreement_id, agreement_item_seq_id`

# Examples

```sql
SELECT * FROM "public"."agreement_item" LIMIT 10;
```
