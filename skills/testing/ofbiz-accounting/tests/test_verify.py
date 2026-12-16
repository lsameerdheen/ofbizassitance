"""Tests for the accounting reply verifier (R-ACCT guard-rails)."""
from __future__ import annotations

from systemonedecition import verify


def test_clean_invoice_reply_passes():
    ok, violations = verify(
        {
            "intent": "invoice",
            "invoice_id": "INV-1001",
            "invoice_total": 120.0,
            "outstanding_amount": 120.0,
        }
    )
    assert ok
    assert violations == []


def test_unbalanced_gl_transaction_violates_r_acct_001():
    ok, violations = verify(
        {"intent": "gl_transaction", "debit_total": 100, "credit_total": 90}
    )
    assert not ok
    assert any("R-ACCT-001" in v for v in violations)


def test_balanced_gl_transaction_passes():
    ok, violations = verify(
        {"intent": "gl_transaction", "debit_total": 100, "credit_total": 100}
    )
    assert ok
    assert violations == []


def test_over_application_violates_r_acct_002():
    ok, violations = verify(
        {
            "intent": "payment_application",
            "applied_amount": 120,
            "outstanding_amount": 100,
            "payment_tolerance": 0.0,
        }
    )
    assert not ok
    assert any("R-ACCT-002" in v for v in violations)


def test_application_within_tolerance_passes():
    ok, _ = verify(
        {
            "intent": "payment_application",
            "applied_amount": 101,
            "outstanding_amount": 100,
            "payment_tolerance": 0.02,
        }
    )
    assert ok


def test_void_with_applied_payment_violates_r_acct_003():
    ok, violations = verify(
        {"intent": "invoice_void", "status": "INVOICE_VOID", "payment_applied": 5}
    )
    assert not ok
    assert any("R-ACCT-003" in v for v in violations)


def test_rewriting_paid_invoice_violates_r_acct_003():
    ok, violations = verify(
        {
            "intent": "invoice_status",
            "previous_status": "INVOICE_PAID",
            "status": "INVOICE_SENT",
        }
    )
    assert not ok
    assert any("R-ACCT-003" in v for v in violations)


def test_reconciling_expense_account_violates_r_acct_004():
    ok, violations = verify(
        {"intent": "gl_reconciliation", "gl_account_type": "EXPENSE"}
    )
    assert not ok
    assert any("R-ACCT-004" in v for v in violations)


def test_reconciling_balance_sheet_account_passes():
    ok, violations = verify(
        {
            "intent": "gl_reconciliation",
            "gl_account_type": "BALANCE_SHEET",
            "gl_account_id": "121100",
        }
    )
    assert ok
    assert violations == []


def test_depreciation_without_life_violates_r_acct_005():
    ok, violations = verify(
        {
            "intent": "fixed_asset_depreciation",
            "purchase_date": "2025-01-01",
            "fixed_asset_dep_method": "SL",
        }
    )
    assert not ok
    assert any("R-ACCT-005" in v for v in violations)


def test_settlement_without_gl_mapping_violates_r_acct_006():
    ok, violations = verify(
        {"intent": "payment_settlement", "has_payment_method_gl_account": False}
    )
    assert not ok
    assert any("R-ACCT-006" in v for v in violations)


def test_tax_from_wrong_source_violates_r_acct_007():
    ok, violations = verify(
        {"intent": "invoice", "tax_amount": 10, "tax_source": "manual_entry"}
    )
    assert not ok
    assert any("R-ACCT-007" in v for v in violations)


def test_tax_from_authority_rate_passes_r_acct_007():
    ok, violations = verify(
        {
            "intent": "invoice",
            "tax_amount": 10,
            "tax_source": "tax_authority_rate_product",
        }
    )
    assert ok
    assert violations == []


def test_missing_intent_is_rejected():
    ok, violations = verify({"status": "success"})
    assert not ok
    assert "missing intent" in violations


def test_non_object_reply_is_rejected():
    ok, violations = verify("not a dict")
    assert not ok
    assert violations == ["reply is not an object"]


def test_archiving_an_open_period_violates_clause_10_2():
    ok, violations = verify(
        {
            "intent": "period_archive",
            "custom_time_period_id": "202603",
            "is_closed": "N",
            "archived": True,
        }
    )
    assert not ok
    assert any("Clause 10.2" in v for v in violations)


def test_archiving_a_closed_period_passes():
    ok, violations = verify(
        {
            "intent": "period_archive",
            "custom_time_period_id": "202603",
            "is_closed": "Y",
            "archived": True,
            "service_substitution": "performFind(CustomTimePeriod) — no archive* service",
        }
    )
    assert ok
    assert violations == []


def test_close_period_must_report_is_closed():
    ok, violations = verify(
        {"intent": "period_close", "custom_time_period_id": "202603", "is_closed": "N"}
    )
    assert not ok
    assert any("Clause 10.1" in v for v in violations)
