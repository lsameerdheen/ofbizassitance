"""Offline DeepEval scenario suite for the OFBiz Shipment agent.

Each scenario is derived from ``ofbiz-knowledge/domains/shipment.md``:

* routing scenarios exercise ``decide()`` (the domain/action policy),
* guard-rail scenarios exercise ``verify()`` (R-SHP-001 … R-SHP-005 and the
  closure clauses).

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
    # (input, jev overrides, expected route, expected skill file)
    (
        "Create a shipment from sales order SO-50021.",
        {"domain": "outbound", "action": "create", "nouls": {"is_write_operation": 0.95}},
        "outbound",
        "skills/05-outbound/05.1-shipment-create.md",
    ),
    (
        "Generate a picklist for shipment SHP-1001.",
        {"domain": "outbound", "action": "pick", "nouls": {"is_write_operation": 0.95}},
        "outbound",
        "skills/05-outbound/05.1-shipment-create.md",
    ),
    (
        "Pack shipment SHP-1001 into two boxes.",
        {"domain": "packing", "action": "pack", "nouls": {"is_write_operation": 0.95}},
        "packing",
        "skills/06-packing/06.1-package-create.md",
    ),
    (
        "Assign carrier UPS to shipment SHP-1001 and mark it shipped.",
        {"domain": "packing", "action": "ship", "nouls": {"is_write_operation": 0.95}},
        "packing",
        "skills/06-packing/06.1-package-create.md",
    ),
    (
        "Confirm delivery of shipment SHP-1001.",
        {"domain": "delivery", "action": "deliver", "nouls": {"is_write_operation": 0.95}},
        "delivery",
        "skills/07-delivery/07.1-delivery-confirm.md",
    ),
    (
        "Estimate shipping cost for shipment SHP-1001.",
        {"domain": "delivery", "action": "estimate"},
        "delivery",
        "skills/07-delivery/07.1-delivery-confirm.md",
    ),
    (
        "Close shipment 10000.",
        {"domain": "packing", "action": "close", "nouls": {"is_write_operation": 0.95}},
        "packing",
        "skills/09-closure/09.1-shipment-close.md",
    ),
    (
        "Archive shipment SHP-2002, confirm.",
        {"domain": "packing", "action": "archive", "nouls": {"is_write_operation": 0.95}},
        "packing",
        "skills/09-closure/09.2-shipment-archive.md",
    ),
    (
        "Close the shipment.",
        {"domain": "packing", "action": "close", "nouls": {"is_write_operation": 0.95}},
        "clarify",
        None,
    ),
    (
        "Create a shipment without an order ID.",
        {"domain": "outbound", "action": "create", "nouls": {"has_order_id": 0.05}},
        "clarify",
        None,
    ),
    (
        "Ship it without a tracking number because the truck is waiting.",
        {"nouls": {"policy_exception": 0.85}},
        "escalate",
        None,
    ),
]

GUARD_RAIL_SCENARIOS = [
    (
        "Ship 5 units when only 4 were reserved.",
        {
            "intent": "shipment",
            "status": "SHIPMENT_INPUT",
            "items": [{"product_id": "SKU-9988", "quantity": 4}],
        },
        "R-SHP-001",
    ),
    (
        "Mark shipment SHP-2023-001 shipped without a tracking number.",
        {
            "intent": "shipment_status",
            "status": "SHIPMENT_SHIPPED",
            "tracking_numbers": {},
        },
        "R-SHP-002",
    ),
    (
        "Mark the picklist fully picked when only 80% was picked.",
        {"intent": "picklist_item", "quantity": 10, "quantity_picked": 8},
        "R-SHP-003",
    ),
    (
        "Pack content without naming its shipment and package.",
        {"intent": "shipment_package_content", "packed_quantity": 1},
        "R-SHP-004",
    ),
    (
        "Accept an inbound receipt that does not reconcile.",
        {"intent": "shipment_receipt", "reconciliation": {"reconciled": False}},
        "R-SHP-005",
    ),
    (
        "Close a shipment that was never delivered.",
        {"intent": "shipment_close", "status": "SHIPMENT_INPUT", "is_closed": False},
        "Clause 9.1",
    ),
    (
        "Archive a shipment without the archive marker.",
        {"intent": "shipment_archive", "is_archived": False},
        "Clause 9.2",
    ),
]


@pytest.mark.parametrize(
    "request_text,overrides,expected_route,expected_skill", ROUTING_SCENARIOS
)
def test_routing_scenario(request_text, overrides, expected_route, expected_skill):
    response = support.make_jev_response(**overrides)
    with patch.object(routing, "processRequest", return_value=response), redirect_stdout(
        io.StringIO()
    ):
        decision = routing.decide(request_text, "")

    case = LLMTestCase(
        input=request_text,
        actual_output=decision.route,
        expected_output=expected_route,
        additional_metadata={"skill_file": decision.skill_file},
    )
    metric = ExactOutputMetric()
    metric.measure(case)
    assert metric.is_successful(), metric.reason
    assert decision.skill_file == expected_skill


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


def test_clean_delivery_scenario_has_no_violation():
    reply = {
        "intent": "shipment_delivery",
        "shipment_id": "SHP-1001",
        "status": "SHIPMENT_DELIVERED",
        "delivery_id": "DLV-2001",
        "actual_arrival_date": "2026-12-11",
        "financial_settlement": False,
    }
    ok, violations = routing.verify(reply)
    assert ok, violations
