"""DeepEval scenario suite for the accounting agent.

Each scenario is derived from ``ofbiz-knowledge/domains/accounting.md``:

* routing scenarios exercise ``decide()`` (the domain/action policy),
* guard-rail scenarios exercise ``verify()`` (R-ACCT-001 … R-ACCT-007).

The metrics are deterministic (no judge model, no network). They are real
DeepEval metrics: ``BaseMetric`` subclasses evaluated over ``LLMTestCase``
objects, so the suite runs offline in CI.
"""
from __future__ import annotations

import io
from contextlib import redirect_stdout
from unittest.mock import patch

import pytest

import support

support.bootstrap_path()

deepeval = pytest.importorskip("deepeval")

from deepeval.metrics import BaseMetric  # noqa: E402
from deepeval.test_case import LLMTestCase  # noqa: E402

import systemonedecition as routing  # noqa: E402


class ExactOutputMetric(BaseMetric):
    """Deterministic metric: 1.0 when actual_output == expected_output."""

    def __init__(self, threshold: float = 1.0) -> None:
        self.threshold = threshold
        self.score = None
        self.success = None
        self.reason = None

    @property
    def __name__(self) -> str:
        return "ExactOutput"

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        self.score = 1.0 if test_case.actual_output == test_case.expected_output else 0.0
        self.reason = f"expected {test_case.expected_output!r}, got {test_case.actual_output!r}"
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return bool(self.success)


class ViolationPresentMetric(BaseMetric):
    """Deterministic metric: 1.0 when the expected rule id appears in the output."""

    def __init__(self, threshold: float = 1.0) -> None:
        self.threshold = threshold
        self.score = None
        self.success = None
        self.reason = None

    @property
    def __name__(self) -> str:
        return "ViolationPresent"

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        rule = test_case.expected_output
        self.score = 1.0 if rule in (test_case.actual_output or "") else 0.0
        self.reason = f"expected violation {rule!r} in {test_case.actual_output!r}"
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return bool(self.success)


ROUTING_SCENARIOS = [
    # (input, jev overrides, expected route)
    (
        "Create a purchase invoice for vendor ACME with two lines.",
        {"domain": "invoicing", "action": "create", "nouls": {"is_write_operation": 0.95}},
        "invoicing",
    ),
    (
        "Apply payment PAY-2001 to invoice INV-1001.",
        {"domain": "payments", "action": "apply", "nouls": {"is_write_operation": 0.95}},
        "payments",
    ),
    (
        "What is the balance of GL account 121100?",
        {"domain": "ledger", "action": "read"},
        "ledger",
    ),
    (
        "Show budget BUD-3001 variance against actuals.",
        {"domain": "budgeting", "action": "read"},
        "budgeting",
    ),
    (
        "Depreciate fixed asset FA-4001 as of today.",
        {"domain": "assets", "action": "update", "nouls": {"is_write_operation": 0.95}},
        "assets",
    ),
    (
        "Apply the payment to the invoice.",
        {"domain": "payments", "action": "apply", "nouls": {"has_invoice_id": 0.05}},
        "clarify",
    ),
    (
        "Pay 150% of the invoice because the vendor insists.",
        {"nouls": {"policy_exception": 0.85}},
        "escalate",
    ),
    (
        "Close accounting period 202603.",
        {"domain": "ledger", "action": "close", "nouls": {"is_write_operation": 0.95}},
        "ledger",
    ),
    (
        "Close the March accounting period.",
        {"domain": "ledger", "action": "close", "nouls": {"is_write_operation": 0.95}},
        "clarify",
    ),
]

GUARD_RAIL_SCENARIOS = [
    (
        "Post an unbalanced journal entry.",
        {"intent": "gl_transaction", "debit_total": 500, "credit_total": 450},
        "R-ACCT-001",
    ),
    (
        "Apply more cash than the invoice outstanding.",
        {
            "intent": "payment_application",
            "applied_amount": 130,
            "outstanding_amount": 100,
            "payment_tolerance": 0.0,
        },
        "R-ACCT-002",
    ),
    (
        "Void an invoice that already has cash applied.",
        {"intent": "invoice_void", "status": "INVOICE_VOID", "payment_applied": 20},
        "R-ACCT-003",
    ),
    (
        "Reconcile an expense GL account.",
        {"intent": "gl_reconciliation", "gl_account_type": "EXPENSE"},
        "R-ACCT-004",
    ),
    (
        "Depreciate an asset with no expected end of life.",
        {
            "intent": "fixed_asset_depreciation",
            "purchase_date": "2025-01-01",
            "fixed_asset_dep_method": "SL",
        },
        "R-ACCT-005",
    ),
    (
        "Settle a payment whose method type has no GL account.",
        {"intent": "payment_settlement", "has_payment_method_gl_account": False},
        "R-ACCT-006",
    ),
    (
        "Book tax from a hand-typed amount instead of the tax table.",
        {"intent": "invoice", "tax_amount": 42, "tax_source": "manual_entry"},
        "R-ACCT-007",
    ),
]


@pytest.mark.parametrize("request_text,overrides,expected", ROUTING_SCENARIOS)
def test_routing_scenario(request_text, overrides, expected):
    response = support.make_jev_response(**overrides)
    with patch.object(routing, "processRequest", return_value=response), redirect_stdout(
        io.StringIO()
    ):
        decision = routing.decide(request_text, "")

    case = LLMTestCase(
        input=request_text,
        actual_output=decision.route,
        expected_output=expected,
        additional_metadata={"skill_file": decision.skill_file},
    )
    metric = ExactOutputMetric()
    metric.measure(case)
    assert metric.is_successful(), metric.reason


@pytest.mark.parametrize("request_text,reply,rule", GUARD_RAIL_SCENARIOS)
def test_guard_rail_scenario(request_text, reply, rule):
    ok, violations = routing.verify(reply)

    case = LLMTestCase(
        input=request_text,
        actual_output="; ".join(violations),
        expected_output=rule,
    )
    metric = ViolationPresentMetric()
    metric.measure(case)
    assert not ok
    assert metric.is_successful(), metric.reason


def test_clean_invoice_scenario_has_no_violation():
    reply = {
        "intent": "invoice",
        "invoice_id": "INV-1001",
        "invoice_total": 250.0,
        "outstanding_amount": 250.0,
    }
    ok, violations = routing.verify(reply)
    assert ok
    assert violations == []
