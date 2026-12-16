---
type: PostgreSQL Table
title: public.fin_account_trans
description: OFBiz accounting table with 19 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/fin_account_trans
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.fin_account_trans

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `fin_account_trans_id` | character varying(20) | no |  | PK |  |
| `fin_account_trans_type_id` | character varying(20) | yes |  | FK |  |
| `fin_account_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `gl_reconciliation_id` | character varying(20) | yes |  | FK |  |
| `transaction_date` | timestamp with time zone | yes |  |  |  |
| `entry_date` | timestamp with time zone | yes |  |  |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `payment_id` | character varying(20) | yes |  | FK |  |
| `order_id` | character varying(20) | yes |  | FK |  |
| `order_item_seq_id` | character varying(20) | yes |  | FK |  |
| `performed_by_party_id` | character varying(20) | yes |  | FK |  |
| `reason_enum_id` | character varying(20) | yes |  | FK |  |
| `comments` | character varying(255) | yes |  |  |  |
| `status_id` | character varying(20) | yes |  | FK |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `reason_enum_id` references [enumeration](/tables/enumeration.md) (`enum_id`)
* `fin_account_id` references [fin_account](/tables/fin_account.md) (`fin_account_id`)
* `gl_reconciliation_id` references [gl_reconciliation](/tables/gl_reconciliation.md) (`gl_reconciliation_id`)
* `order_id, order_item_seq_id` references [order_item](/tables/order_item.md) (`order_id, order_item_seq_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `performed_by_party_id` references [party](/tables/party.md) (`party_id`)
* `payment_id` references [payment](/tables/payment.md) (`payment_id`)
* `status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `fin_account_trans_type_id` references [fin_account_trans_type](/tables/fin_account_trans_type.md) (`fin_account_trans_type_id`)

# Referenced by

* [acctg_trans](/tables/acctg_trans.md) via `fin_account_trans_id`
* [fin_account_trans_attribute](/tables/fin_account_trans_attribute.md) via `fin_account_trans_id`
* [payment](/tables/payment.md) via `fin_account_trans_id`
* [return_item_response](/tables/return_item_response.md) via `fin_account_trans_id`

# Examples

```sql
SELECT * FROM "public"."fin_account_trans" LIMIT 10;
```
