---
type: PostgreSQL Table
title: public.acctg_trans_entry
description: OFBiz accounting table with 29 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/acctg_trans_entry
tags: [ofbiz, accounting, pii]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: true
classified_by: rules
row_estimate: 70
---

# public.acctg_trans_entry

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `acctg_trans_id` | character varying(20) | no |  | PK |  |
| `acctg_trans_entry_seq_id` | character varying(20) | no |  | PK |  |
| `acctg_trans_entry_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `voucher_ref` | character varying(60) | yes |  |  |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `their_party_id` | character varying(20) | yes |  |  |  |
| `product_id` | character varying(20) | yes |  |  |  |
| `their_product_id` | character varying(20) | yes |  |  |  |
| `inventory_item_id` | character varying(20) | yes |  | FK |  |
| `gl_account_type_id` | character varying(20) | yes |  | FK |  |
| `gl_account_id` | character varying(20) | yes |  | FK |  |
| `organization_party_id` | character varying(20) | yes |  | FK |  |
| `amount` | numeric(18,2) | yes |  |  |  |
| `currency_uom_id` | character varying(20) | yes |  | FK |  |
| `orig_amount` | numeric(18,2) | yes |  |  |  |
| `orig_currency_uom_id` | character varying(20) | yes |  | FK |  |
| `debit_credit_flag` | character(1) | yes |  |  |  |
| `due_date` | date | yes |  |  |  |
| `group_id` | character varying(20) | yes |  |  |  |
| `tax_id` | character varying(20) | yes |  |  |  |
| `reconcile_status_id` | character varying(20) | yes |  | FK |  |
| `settlement_term_id` | character varying(20) | yes |  | FK |  |
| `is_summary` | character(1) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `acctg_trans_id` references [acctg_trans](/tables/acctg_trans.md) (`acctg_trans_id`)
* `acctg_trans_entry_type_id` references [acctg_trans_entry_type](/tables/acctg_trans_entry_type.md) (`acctg_trans_entry_type_id`)
* `currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `gl_account_id, organization_party_id` references [gl_account_organization](/tables/gl_account_organization.md) (`gl_account_id, organization_party_id`)
* `gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `gl_account_type_id` references [gl_account_type](/tables/gl_account_type.md) (`gl_account_type_id`)
* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `orig_currency_uom_id` references [uom](/tables/uom.md) (`uom_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `reconcile_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `settlement_term_id` references [settlement_term](/tables/settlement_term.md) (`settlement_term_id`)

# Referenced by

* [gl_reconciliation_entry](/tables/gl_reconciliation_entry.md) via `acctg_trans_id, acctg_trans_entry_seq_id`

# Examples

```sql
SELECT * FROM "public"."acctg_trans_entry" LIMIT 10;
```
