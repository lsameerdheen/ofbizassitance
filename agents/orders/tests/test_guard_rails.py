"""Structural guard-rail tests (the R-ORD-* rules live in ``verify``)."""
from __future__ import annotations

import pytest

import systemonedecition as routing


@pytest.mark.parametrize(
    "reply",
    [
        {"intent": "read", "order_id": "10024"},
        {"intent": "quote", "quote_id": "Q-2026-0007", "status": "finalized"},
        {"intent": "invoice", "amount": 120.0},
        {"intent": "return", "return_quantity": 1, "returnable_quantity": 2},
    ],
)
def test_valid_replies_pass(reply):
    ok, violations = routing.verify(reply)
    assert ok is True
    assert violations == []


def test_return_quantity_cannot_exceed_returnable():
    ok, violations = routing.verify(
        {"intent": "return", "return_quantity": 5, "returnable_quantity": 2}
    )
    assert ok is False
    assert any("R-ORD-004" in v for v in violations)


def test_negative_invoice_amount_is_rejected():
    ok, violations = routing.verify({"intent": "invoice", "amount": -1})
    assert ok is False
    assert any("R-ORD-005" in v for v in violations)


def test_missing_intent_is_rejected():
    ok, violations = routing.verify({"order_id": "10024"})
    assert ok is False
    assert "missing intent" in violations


def test_non_object_reply_is_rejected():
    ok, violations = routing.verify("not a dict")
    assert ok is False
    assert violations
