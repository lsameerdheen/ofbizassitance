---
type: PostgreSQL Table
title: public.acctg_trans
description: OFBiz accounting table with 32 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/acctg_trans
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
---

# public.acctg_trans

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `acctg_trans_id` | character varying(20) | no |  | PK |  |
| `acctg_trans_type_id` | character varying(20) | yes |  | FK |  |
| `description` | character varying(255) | yes |  |  |  |
| `transaction_date` | timestamp with time zone | yes |  |  |  |
| `is_posted` | character(1) | yes |  |  |  |
| `posted_date` | timestamp with time zone | yes |  |  |  |
| `scheduled_posting_date` | timestamp with time zone | yes |  |  |  |
| `gl_journal_id` | character varying(20) | yes |  | FK |  |
| `gl_fiscal_type_id` | character varying(20) | yes |  | FK |  |
| `voucher_ref` | character varying(60) | yes |  |  |  |
| `voucher_date` | timestamp with time zone | yes |  |  |  |
| `group_status_id` | character varying(20) | yes |  | FK |  |
| `fixed_asset_id` | character varying(20) | yes |  | FK |  |
| `inventory_item_id` | character varying(20) | yes |  | FK |  |
| `physical_inventory_id` | character varying(20) | yes |  | FK |  |
| `party_id` | character varying(20) | yes |  | FK |  |
| `role_type_id` | character varying(20) | yes |  | FK |  |
| `invoice_id` | character varying(20) | yes |  | FK |  |
| `payment_id` | character varying(20) | yes |  | FK |  |
| `fin_account_trans_id` | character varying(20) | yes |  | FK |  |
| `shipment_id` | character varying(20) | yes |  | FK |  |
| `receipt_id` | character varying(20) | yes |  | FK |  |
| `work_effort_id` | character varying(20) | yes |  | FK |  |
| `their_acctg_trans_id` | character varying(60) | yes |  |  |  |
| `created_date` | timestamp with time zone | yes |  |  |  |
| `created_by_user_login` | character varying(255) | yes |  |  |  |
| `last_modified_date` | timestamp with time zone | yes |  |  |  |
| `last_modified_by_user_login` | character varying(255) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `fixed_asset_id` references [fixed_asset](/tables/fixed_asset.md) (`fixed_asset_id`)
* `fin_account_trans_id` references [fin_account_trans](/tables/fin_account_trans.md) (`fin_account_trans_id`)
* `gl_fiscal_type_id` references [gl_fiscal_type](/tables/gl_fiscal_type.md) (`gl_fiscal_type_id`)
* `gl_journal_id` references [gl_journal](/tables/gl_journal.md) (`gl_journal_id`)
* `group_status_id` references [status_item](/tables/status_item.md) (`status_id`)
* `inventory_item_id` references [inventory_item](/tables/inventory_item.md) (`inventory_item_id`)
* `inventory_item_id, physical_inventory_id` references [inventory_item_variance](/tables/inventory_item_variance.md) (`inventory_item_id, physical_inventory_id`)
* `invoice_id` references [invoice](/tables/invoice.md) (`invoice_id`)
* `party_id` references [party](/tables/party.md) (`party_id`)
* `payment_id` references [payment](/tables/payment.md) (`payment_id`)
* `physical_inventory_id` references [physical_inventory](/tables/physical_inventory.md) (`physical_inventory_id`)
* `role_type_id` references [role_type](/tables/role_type.md) (`role_type_id`)
* `shipment_id` references [shipment](/tables/shipment.md) (`shipment_id`)
* `receipt_id` references [shipment_receipt](/tables/shipment_receipt.md) (`receipt_id`)
* `acctg_trans_type_id` references [acctg_trans_type](/tables/acctg_trans_type.md) (`acctg_trans_type_id`)
* `work_effort_id` references [work_effort](/tables/work_effort.md) (`work_effort_id`)

# Referenced by

* [acctg_trans_attribute](/tables/acctg_trans_attribute.md) via `acctg_trans_id`
* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `acctg_trans_id`

# Examples

```sql
SELECT * FROM "public"."acctg_trans" LIMIT 10;
```
