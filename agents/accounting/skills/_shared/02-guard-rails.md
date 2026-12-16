---
skill_id: ofbiz-accounting.shared.guard-rails
name: accounting_guard_rails
description: Core business rules and safety constraints for the accounting domain.
---

# Accounting Guard Rails (R-ACCT)

## Rule Definitions
- **R-ACCT-001**: Every `acctg_trans` must have entries where $\sum$ debit = $\sum$ credit.
- **R-ACCT-002**: `payment_application.amount_applied` cannot exceed `invoice.outstanding` at apply time.
- **R-ACCT-003**: Invoices in `PAID` or `VOID` are read-only (immutable except via reversal).
- **R-ACCT-004**: `gl_reconciliation` must refer to a `gl_account` with `gl_account_type` = `BALANCE_SHEET` or `INCOME_STATEMENT`.
- **R-ACCT-005**: `fixed_asset.depreciation` requires `purchase_date`, `expected_end_of_life`, and a `fixed_asset_dep_method`.
- **R-ACCT-006**: A payment can only be settled when `payment_method_type` has a configured `payment_method_type_gl_account`.
- **R-ACCT-007**: Tax lines must be derived from `tax_authority_rate_product` where `from_date <= invoice_date <= thru_date`.

## State Machine Constraints
- **Invoice Status Flow**: 
  - `INVOICE_CREATED` $\rightarrow$ `INVOICE_APPROVED` $\rightarrow$ `INVOICE_SENT` $\rightarrow$ `INVOICE_PAID`
  - Rejections: `INVOICE_APPROVED` $\rightarrow$ `INVOICE_REJECTED`
  - Voiding: Only allowed if `payment_applied == 0`.
- **Payment Status Flow**:
  - `PAYMENT_NOT_RECEIVED` $\rightarrow$ `PAYMENT_RECEIVED` $\rightarrow$ `PAYMENT_SETTLED`

## Operational Constraints
- No automated payment release: The system can only set state to `INVOICE_SENT` (AP) or `INVOICE_APPROVED` (AR). Settlement and disbursement require human intervention.
- Mandatory check for `amount_sensitive` actions.
