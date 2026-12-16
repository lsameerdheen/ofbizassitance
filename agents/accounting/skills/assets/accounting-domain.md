---
name: accounting-domain
description: Core documentation for the accounting domain including rules, formulas, and state machines.
---

# Accounting Domain Data

## Rules (R-ACCT)
1. **R-ACCT-001**: Every `acctg_trans` must have entries where $\sum$ debit = $\sum$ credit.
2. **R-ACCT-002**: `payment_application.amount_applied` cannot exceed `invoice.outstanding` at apply time.
3. **R-ACCT-003**: Invoices in `PAID` or `VOID` are read-only (immutable except via reversal).
4. **R-ACCT-004**: `gl_reconciliation` must reference a `gl_account` with `gl_account_type` = `BALANCE_SHEET` or `INCOME_STATEMENT`.
5. **R-ACCT-005**: `fixed_asset.depreciation` requires `purchase_date`, `expected_end_of_life`, and a `fixed_asset_dep_method`.
6. **R-ACCT-006**: A payment can only be settled when `payment_method_type` has a configured `payment_method_type_gl_account`.
7. **R-ACCT-007**: Tax lines must be derived from `tax_authority_rate_product` where `from_date <= invoice_date <= thru_date`.

## Formulas
- `invoice_item_total`: `quantity * unit_price` (including discounts/taxes)
- `invoice_subtotal`: sum of all items
- `invoice_total`: `invoice_subtotal + tax_amount`
- `invoice_outstanding`: `invoice_total - amount_paid`
- `gl_account_balance`: current balance in ledger
- `budget_variance`: `budgeted_amount - actual_spent`
- `budget_utilization_pct`: `(actual_spent / budget_amount) * 100`
- `straight_line_depreciation`: `(cost - salvage_value) / useful_life`
- `annual_effective_tax_rate`: derived from current tax rules.
- `fin_account_balance`: sum of ledger entries for a specific account.

## State Machines
**Invoice Status:**
`INVOICE_CREATED` $\rightarrow$ `INVOICE_APPROVED` $\rightarrow$ `INVOICE_SENT` $\rightarrow$ `INVOICE_PAID`
- Rejections: `INVOICE_APPROVED` $\rightarrow$ `INVOICE_REJECTED`
- Voiding: `INVOICE_CREATED` $\rightarrow$ `INVOICE_VOID` (requires `payment_applied == 0`)

**Payment Status:**
`PAYMENT_NOT_RECEIVED` $\rightarrow$ `PAYMENT_RECEIVED` $\rightarrow$ `PAYMENT_SETTLED`
- Failures: `PAYMENT_DECLINED`, `PAYMENT_CANCELLED`
