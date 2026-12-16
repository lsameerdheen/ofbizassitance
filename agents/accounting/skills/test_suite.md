---
skill_id: ofbiz-accounting.test-suite
name: test_suite
description: Accounting agent test suite notes.
---

# Test Suite for Accounting Module

This suite contains unit tests and validation logic for the accounting domain.

## Included Tests
- **Decision Logic**: Verifies that `decide()` correctly routes to invoicing, payments, ledger, budgeting, or assets.
- **Guard Rails**: Validates that rules R-ACCT-001 through R-ACCT-007 are enforced in both tools and the `verify()` function.
- **Formulas**: Ensures calculations for `invoice_total`, `budget_variance`, and others match specified formulas.

## Environment Configuration
To run these tests, ensure you have set:
- `ACCOUNT_PAYMENT_TOLERANCE` (e.g., 0.01)
- `ACCOUNT_PRICE_TOLERANCE` (e.g., 0.01)
