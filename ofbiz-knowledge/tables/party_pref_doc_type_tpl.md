---
type: PostgreSQL Table
title: public.party_pref_doc_type_tpl
description: OFBiz party table with 12 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_pref_doc_type_tpl
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_pref_doc_type_tpl

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_pref_doc_type_tpl_id` | character varying(20) | no |  | PK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `from_date` | timestamp with time zone | yes |  |  |  |
| `thru_date` | timestamp with time zone | yes |  |  |  |
| `invoice_type_id` | character varying(20) | yes |  | FK |  |
| `order_type_id` | character varying(20) | yes |  | FK |  |
| `quote_type_id` | character varying(20) | yes |  | FK |  |
| `custom_screen_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `invoice_type_id` references [invoice_type](/tables/invoice_type.md) (`invoice_type_id`)
* `order_type_id` references [order_type](/tables/order_type.md) (`order_type_id`)
* `party_id` references [party_acctg_preference](/tables/party_acctg_preference.md) (`party_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `quote_type_id` references [quote_type](/tables/quote_type.md) (`quote_type_id`)

# Examples

```sql
SELECT * FROM "public"."party_pref_doc_type_tpl" LIMIT 10;
```
