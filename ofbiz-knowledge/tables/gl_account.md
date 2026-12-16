---
type: PostgreSQL Table
title: public.gl_account
description: OFBiz accounting table with 15 columns.
resource: postgresql://db.cbdajaqkstpxtokptkja.supabase.co:5432/ofbiz/public/gl_account
tags: [ofbiz, accounting]
status: stable
generated: {by: ofbiz-okf/0.1.0, at: '2026-10-16T05:51:31Z'}
ofbiz_domain: accounting
contains_pii: false
classified_by: rules
row_estimate: 464
---

# public.gl_account

# Schema

| Column | Type | Nullable | Default | Key | Description |
|---|---|---|---|---|---|
| `gl_account_id` | character varying(20) | no |  | PK |  |
| `gl_account_type_id` | character varying(20) | yes |  | FK |  |
| `gl_account_class_id` | character varying(20) | yes |  | FK |  |
| `gl_resource_type_id` | character varying(20) | yes |  | FK |  |
| `gl_xbrl_class_id` | character varying(20) | yes |  | FK |  |
| `parent_gl_account_id` | character varying(20) | yes |  | FK |  |
| `account_code` | character varying(100) | yes |  |  |  |
| `account_name` | character varying(100) | yes |  |  |  |
| `description` | character varying(255) | yes |  |  |  |
| `product_id` | character varying(20) | yes |  |  |  |
| `external_id` | character varying(20) | yes |  |  |  |
| `last_updated_stamp` | timestamp with time zone | yes |  |  |  |
| `last_updated_tx_stamp` | timestamp with time zone | yes |  |  |  |
| `created_stamp` | timestamp with time zone | yes |  |  |  |
| `created_tx_stamp` | timestamp with time zone | yes |  |  |  |

# Relationships

* `gl_account_class_id` references [gl_account_class](/tables/gl_account_class.md) (`gl_account_class_id`)
* `parent_gl_account_id` references [gl_account](/tables/gl_account.md) (`gl_account_id`)
* `gl_resource_type_id` references [gl_resource_type](/tables/gl_resource_type.md) (`gl_resource_type_id`)
* `gl_account_type_id` references [gl_account_type](/tables/gl_account_type.md) (`gl_account_type_id`)
* `gl_xbrl_class_id` references [gl_xbrl_class](/tables/gl_xbrl_class.md) (`gl_xbrl_class_id`)

# Referenced by

* [acctg_trans_entry](/tables/acctg_trans_entry.md) via `gl_account_id`
* [fin_account](/tables/fin_account.md) via `post_to_gl_account_id`
* [fin_account_type_gl_account](/tables/fin_account_type_gl_account.md) via `gl_account_id`
* [fixed_asset_type_gl_account](/tables/fixed_asset_type_gl_account.md) via `acc_dep_gl_account_id`
* [fixed_asset_type_gl_account](/tables/fixed_asset_type_gl_account.md) via `asset_gl_account_id`
* [fixed_asset_type_gl_account](/tables/fixed_asset_type_gl_account.md) via `dep_gl_account_id`
* [fixed_asset_type_gl_account](/tables/fixed_asset_type_gl_account.md) via `loss_gl_account_id`
* [fixed_asset_type_gl_account](/tables/fixed_asset_type_gl_account.md) via `profit_gl_account_id`
* [gl_account](/tables/gl_account.md) via `parent_gl_account_id`
* [gl_account_category_member](/tables/gl_account_category_member.md) via `gl_account_id`
* [gl_account_group_member](/tables/gl_account_group_member.md) via `gl_account_id`
* [gl_account_history](/tables/gl_account_history.md) via `gl_account_id`
* [gl_account_organization](/tables/gl_account_organization.md) via `gl_account_id`
* [gl_account_role](/tables/gl_account_role.md) via `gl_account_id`
* [gl_account_type_default](/tables/gl_account_type_default.md) via `gl_account_id`
* [gl_budget_xref](/tables/gl_budget_xref.md) via `gl_account_id`
* [gl_reconciliation](/tables/gl_reconciliation.md) via `gl_account_id`
* [invoice_item](/tables/invoice_item.md) via `override_gl_account_id`
* [invoice_item_type](/tables/invoice_item_type.md) via `default_gl_account_id`
* [invoice_item_type_gl_account](/tables/invoice_item_type_gl_account.md) via `gl_account_id`
* [order_adjustment](/tables/order_adjustment.md) via `override_gl_account_id`
* [order_item](/tables/order_item.md) via `override_gl_account_id`
* [party_gl_account](/tables/party_gl_account.md) via `gl_account_id`
* [payment](/tables/payment.md) via `override_gl_account_id`
* [payment_application](/tables/payment_application.md) via `override_gl_account_id`
* [payment_method](/tables/payment_method.md) via `gl_account_id`
* [payment_method_type](/tables/payment_method_type.md) via `default_gl_account_id`
* [payment_method_type_gl_account](/tables/payment_method_type_gl_account.md) via `gl_account_id`
* [product_category_gl_account](/tables/product_category_gl_account.md) via `gl_account_id`
* [product_gl_account](/tables/product_gl_account.md) via `gl_account_id`
* [quote_adjustment](/tables/quote_adjustment.md) via `override_gl_account_id`
* [return_adjustment](/tables/return_adjustment.md) via `override_gl_account_id`
* [tax_authority_gl_account](/tables/tax_authority_gl_account.md) via `gl_account_id`
* [variance_reason_gl_account](/tables/variance_reason_gl_account.md) via `gl_account_id`

# Examples

```sql
SELECT * FROM "public"."gl_account" LIMIT 10;
```
