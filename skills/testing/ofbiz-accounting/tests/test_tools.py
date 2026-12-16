"""Deterministic tests for the accounting tool layer (formulas + guard wiring).

The MCP client is never called: ``fastmcp`` is stubbed before the tools module
is imported, and only pure helpers / tool groups are exercised.
"""
from __future__ import annotations

import sys
import types

import support

# The tools module imports ``fastmcp.Client`` at module import; the offline
# suite has no MCP stack, so install a do-nothing stub first.
if "fastmcp" not in sys.modules:
    _fastmcp = types.ModuleType("fastmcp")

    class _Client:  # pragma: no cover - never instantiated here
        def __init__(self, *args, **kwargs):
            pass

    _fastmcp.Client = _Client
    sys.modules["fastmcp"] = _fastmcp

support.bootstrap_path()

import tools.ofbiz_tools as tools  # noqa: E402


def test_f1_f4_invoice_math():
    items = [
        {"quantity": 2, "amount": 10.0},
        {"quantity": 1, "amount": 5.0, "taxAmount": 1.0, "taxPercentage": 10.0},
    ]
    subtotal = tools.invoice_subtotal(items)
    total = tools.invoice_total(subtotal, adjustment_amount=2.0, tax_total=3.0)
    outstanding = tools.invoice_outstanding(total, applied=4.0)

    assert tools.invoice_item_total(items[0]) == 20.0
    assert tools.invoice_item_total(items[1]) == 5.9
    assert round(subtotal, 6) == 25.9
    assert round(total, 6) == 30.9
    assert round(outstanding, 6) == 26.9


def test_f5_gl_balance_debits_minus_credits():
    entries = [
        {"debitCreditFlag": "D", "amount": 100},
        {"debitCreditFlag": "C", "amount": 70},
        {"debitCreditFlag": "C", "amount": 30},
    ]
    assert tools.gl_account_balance(entries) == 0.0


def test_f6_f7_budget_variance_and_utilization():
    assert tools.budget_variance(120.0, 100.0) == 20.0
    assert tools.budget_utilization_pct(50.0, 200.0) == 25.0
    assert tools.budget_utilization_pct(50.0, 0.0) == 0.0


def test_f8_straight_line_depreciation():
    assert tools.straight_line_depreciation(1000.0, 100.0, 5.0) == 180.0
    assert tools.straight_line_depreciation(1000.0, 100.0, 0.0) == 0.0


def test_f9_annual_effective_tax_rate():
    assert tools.annual_effective_tax_rate(15.0, 100.0, 50.0) == 0.1
    assert tools.annual_effective_tax_rate(15.0, 0.0) == 0.0


def test_f10_financial_account_balance():
    txns = [
        {"direction": "CREDIT", "amount": 200},
        {"direction": "DEBIT", "amount": 50},
    ]
    assert tools.fin_account_balance(txns) == 150.0


def test_period_window_filter():
    in_window = tools._in_period_window("2026-03-15 00:00:00", "2026-03-01", "2026-03-31")
    before = tools._in_period_window("2026-02-28", "2026-03-01", "2026-03-31")
    after = tools._in_period_window("2026-04-01", "2026-03-01", "2026-03-31")
    missing = tools._in_period_window(None, "2026-03-01", "2026-03-31")

    assert in_window
    assert not before
    assert not after
    assert not missing


def test_tool_groups_are_disjoint_and_cover_all_tools():
    groups = {
        "invoicing": {t.name for t in tools.INVOICING_TOOLS},
        "payments": {t.name for t in tools.PAYMENT_TOOLS},
        "ledger": {t.name for t in tools.LEDGER_TOOLS},
        "budgeting": {t.name for t in tools.BUDGETING_TOOLS},
        "assets": {t.name for t in tools.ASSET_TOOLS},
        "closure": {t.name for t in tools.CLOSURE_TOOLS},
    }
    for name, group in groups.items():
        assert group, name
    # No subagent tool leaks into another domain group.
    names = list(groups)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert groups[a].isdisjoint(groups[b]), (a, b)

    assert {t.name for t in tools.CLOSURE_TOOLS} == {"close_period", "archive_period"}


def test_invoice_state_machine_is_terminal_after_paid_and_void():
    assert tools.INVOICE_TRANSITIONS["INVOICE_PAID"] == set()
    assert tools.INVOICE_TRANSITIONS["INVOICE_VOID"] == set()
    assert tools.INVOICE_IMMUTABLE == {"INVOICE_PAID", "INVOICE_VOID"}


def test_payment_state_machine_is_terminal_after_settled():
    assert tools.PAYMENT_TRANSITIONS["PAYMENT_SETTLED"] == set()
    assert tools.PAYMENT_TRANSITIONS["PAYMENT_RECEIVED"] >= {
        "PAYMENT_SETTLED",
        "PAYMENT_DECLINED",
        "PAYMENT_CANCELLED",
    }
