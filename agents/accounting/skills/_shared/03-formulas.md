---
skill_id: ofbiz-accounting.shared.formulas
name: accounting_formulas
description: Mathematical formulas for the accounting domain.
---

# Accounting Formulas

These formulas are calculated within the tools and the `verify()` function to ensure accuracy before system commitment.

1. **Invoice Calculations**:
   - `invoice_item_total`: $quantity \times unit\_price$ (including discounts/taxes)
   - `invoice_subtotal`: $\sum(invoice\_item\_total)$
   - `invoice_total`: $invoice\_subtotal + tax\_amount$
   - `invoice_outstanding`: $invoice\_total - amount\_paid$

2. **Ledger Calculations**:
   - `gl_account_balance`: Current balance in the GL account.
   - `fin_account_balance`: Sum of ledger entries for a specific account.

3. **Budget & Asset Calculations**:
   - `budget_variance`: $budget\_amount - actual\_spent$
   - `budget_utilization_pct`: $(actual\_spent / budget\_amount) \times 100$
   - `straight_line_depreciation`: $(cost - salvage\_value) / useful\_life$
   - `annual_effective_tax_rate`: Derived from current tax rules.
