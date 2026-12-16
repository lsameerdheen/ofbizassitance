# subagents/delivery_agent.py
"""Delivery subagent — owns Clauses 7.1 / 7.2 / 7.3 of the shipment spec.

Delegated to by the parent when the user's intent is:
  • confirm delivery of a shipped shipment
  • process an inbound shipment receipt
  • estimate shipping cost
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import DELIVERY_TOOLS
from subagents._common import DELIVERY_SYSTEM_PROMPT
from subagents._factory import build_shipment_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("delivery subagent called")
    return build_shipment_subagent(
        name="delivery",
        description=(
            "Owns the destination side of an OFBiz shipment: confirm delivery, "
            "process inbound shipment receipts, and estimate shipping cost / "
            "expected delivery date. Delegate here for anything about "
            "deliveries, receipts or shipping cost."
        ),
        system_prompt=DELIVERY_SYSTEM_PROMPT,
        tools=DELIVERY_TOOLS,
        skill_files=[
            "./skills/07-delivery/07.1-delivery-confirm.md",
            "./skills/07-delivery/07.2-inbound-receipt.md",
            "./skills/07-delivery/07.3-cost-estimate.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
