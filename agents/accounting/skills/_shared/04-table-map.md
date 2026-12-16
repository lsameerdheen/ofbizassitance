---
skill_id: ofbiz-accounting.shared.table-map
name: accounting_table_map
description: Mapping of data tables for the accounting domain.
---

# Accounting Table Map

This document maps logical concepts to physical database tables or entities used in the system.

| Concept | Tables / Entities | Description |
| :--- | :--- | :--- |
| Invoice | `invoice`, `invoice_item` | Customer and vendor bill headers and line items. |
| Payment | `payment`, `payment_application` | Records of payments received or sent. |
| GL Account | `gl_account` | Standard accounts used for tracking balances. |
| Transaction | `acctg_trans`, `acctg_trans_entry` | Double-entry bookkeeping entries. |
| Budget | `budget`, `budget_item` | Tracking of approved spending limits. |
| Fixed Asset | `fixed_asset`, `fixed_asset_maint` | Physical assets and their maintenance history. |
| Tax Rate | `tax_authority_rate_product` | Configuration for tax calculations. |
| Vendor/Customer| `party` | Entities engaged in business transactions. |
