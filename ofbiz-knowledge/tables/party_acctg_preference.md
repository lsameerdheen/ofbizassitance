---
type: PostgreSQL Table
title: public.party_acctg_preference
description: OFBiz party table with 24 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/party_acctg_preference
tags: [ofbiz, party]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: party
contains_pii: false
classified_by: rules
---

# public.party_acctg_preference

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `party_id` | character varying(20) | no |  | PK |  |
| `fiscal_year_start_month` | numeric(20,0) | yes |  |  |  |
| `fiscal_year_start_day` | numeric(20,0) | yes |  |  |  |
| `tax_form_id` | character varying(20) | yes |  | FK |  |
| `cogs_method_id` | character varying(20) | yes |  | FK |  |
| `base_currency_uom_id` | character varying(20) | yes |  | FK |  |
| `invoice_seq_cust_meth_id` | character varying(20) | yes |  | FK |  |
| `invoice_id_prefix` | character varying(10) | yes |  |  |  |
| `last_invoice_number` | numeric(20,0) | yes |  |  |  |
| `last_invoice_restart_date` | timestamp with time zone | yes |  |  |  |
| `use_invoice_id_for_returns` | character(1) | yes |  |  |  |
| `quote_seq_cust_meth_id` | character varying(20) | yes |  | FK |  |
| `quote_id_prefix` | character varying(10) | yes |  |  |  |
| `last_quote_number` | numeric(20,0) | yes |  |  |  |
| `order_seq_cust_meth_id` | character varying(20) | yes |  | FK |  |
| `order_id_prefix` | character varying(10) | yes |  |  |  |
| `last_order_number` | numeric(20,0) | yes |  |  |  |
| `refund_payment_method_id` | character varying(20) | yes |  | FK |  |
| `error_gl_journal_id` | character varying(20) | yes |  | FK |  |
| `enable_accounting` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `base_currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `cogs_method_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `error_gl_journal_id` references [gl_journal](/tables/gl_journal.md) (`gl_journal_id`)
* `invoice_seq_cust_meth_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `order_seq_cust_meth_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `refund_payment_method_id` references [payment_method](/tables/payment_method.md) (`payment_method_id`)
* `quote_seq_cust_meth_id` references [custom_method](/tables/custom_method.md) (`custom_method_id`)
* `tax_form_id` references [enumeration](/tables/enumeration.md) (`enum_id`)

# Referenced by

* [party_pref_doc_type_tpl](/tables/party_pref_doc_type_tpl.md) via `party_id`

# Examples

```sql
SELECT * FROM "public"."party_acctg_preference" LIMIT 10;
```
