---
type: PostgreSQL Table
title: public.agreement
description: OFBiz order table with 17 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/agreement
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.agreement

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `agreement_id` | character varying(20) | no |  | PK |  |
| `product_id` | character varying(20) | yes |  | FK |  |
| `party_id_from` | character varying(20) | yes |  | FK |  |
| `party_id_to` | character varying(20) | yes |  | FK |  |
| `role_type_id_from` | character varying(20) | yes |  | FK |  |
| `role_type_id_to` | character varying(20) | yes |  | FK |  |
| `agreement_type_id` | character varying(20) | yes |  | FK |  |
| `agreement_date` | timestamp with time zone | yes |  |  |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `text_data` | text | yes |  |  |  |
| `status_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `party_id_from, role_type_id_from` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `product_id` references [product](/tables/product.md) (`product_id`)
* `party_id_to, role_type_id_to` references [party_role](/tables/party_role.md) (`party_id, role_type_id`)
* `agreement_type_id` references [agreement_type](/tables/agreement_type.md) (`agreement_type_id`)

# Referenced by

* [addendum](/tables/addendum.md) via `agreement_id`
* [agreement_attribute](/tables/agreement_attribute.md) via `agreement_id`
* [agreement_content](/tables/agreement_content.md) via `agreement_id`
* [agreement_geographical_applic](/tables/agreement_geographical_applic.md) via `agreement_id`
* [agreement_item](/tables/agreement_item.md) via `agreement_id`
* [agreement_party_applic](/tables/agreement_party_applic.md) via `agreement_id`
* [agreement_role](/tables/agreement_role.md) via `agreement_id`
* [agreement_status](/tables/agreement_status.md) via `agreement_id`
* [agreement_term](/tables/agreement_term.md) via `agreement_id`
* [agreement_work_effort_applic](/tables/agreement_work_effort_applic.md) via `agreement_id`
* [order_item_ship_group](/tables/order_item_ship_group.md) via `supplier_agreement_id`

# Examples

```sql
SELECT * FROM "public"."agreement" LIMIT 10;
```
