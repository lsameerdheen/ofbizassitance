# subagents/outbound_agent.py
"""Outbound subagent — owns Clauses 5.1 / 5.2 of the shipment spec.

Delegated to by the parent when the user's intent is:
  • create a shipment from a sales order
  • generate / progress a picklist
  • mark the shipment picked
  • inspect shipment status
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import OUTBOUND_TOOLS
from subagents._common import OUTBOUND_SYSTEM_PROMPT
from subagents._factory import build_shipment_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("outbound subagent called")
    return build_shipment_subagent(
        name="outbound",
        description=(
            "Owns the outbound leg of an OFBiz shipment: create the shipment "
            "from a sales order with its items, generate and progress the "
            "picklist, mark it picked and inspect status. Delegate here for "
            "anything about shipment creation or picking."
        ),
        system_prompt=OUTBOUND_SYSTEM_PROMPT,
        tools=OUTBOUND_TOOLS,
        skill_files=[
            "./skills/05-outbound/05.1-shipment-create.md",
            "./skills/05-outbound/05.2-picklist-generate.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
