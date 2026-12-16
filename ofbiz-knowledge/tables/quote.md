---
type: PostgreSQL Table
title: public.quote
description: OFBiz order table with 16 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/quote
tags: [ofbiz, order]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: order
contains_pii: false
classified_by: rules
---

# public.quote

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `quote_id` | character varying(20) | no |  | PK |  |
| `quote_type_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `issue_date` | timestamp with time zone | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `product_store_id` | character varying(20) | yes |  | FK |  |
| `sales_channel_enum_id` | character varying(20) | yes |  | FK |  |
| `valid_from_date` | timestamp with time zone | yes |  |  |  |
| `valid_thru_date` | timestamp with time zone | yes |  |  |  |
| `quote_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `sales_channel_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `product_store_id` references [product_store](/tables/product_store.md) (`product_store_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `quote_type_id` references [quote_type](/tables/quote_type.md) (`quote_type_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)

# Referenced by

* [quote_adjustment](/tables/quote_adjustment.md) via `quote_id`
* [quote_attribute](/tables/quote_attribute.md) via `quote_id`
* [quote_coefficient](/tables/quote_coefficient.md) via `quote_id`
* [quote_item](/tables/quote_item.md) via `quote_id`
* [quote_note](/tables/quote_note.md) via `quote_id`
* [quote_role](/tables/quote_role.md) via `quote_id`
* [quote_term](/tables/quote_term.md) via `quote_id`
* [quote_work_effort](/tables/quote_work_effort.md) via `quote_id`
* [sales_opportunity_quote](/tables/sales_opportunity_quote.md) via `quote_id`

# Examples

```sql
SELECT * FROM "public"."quote" LIMIT 10;
```
