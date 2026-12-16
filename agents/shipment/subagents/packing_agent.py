# subagents/packing_agent.py
"""Packing subagent — owns Clauses 6.1 / 6.2 of the shipment spec.

Delegated to by the parent when the user's intent is:
  • pack the shipment and create packages
  • choose a carrier and route
  • mark the shipment packed
  • inspect packages
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PACKING_TOOLS
from subagents._common import PACKING_SYSTEM_PROMPT
from subagents._factory import build_shipment_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("packing subagent called")
    return build_shipment_subagent(
        name="packing",
        description=(
            "Owns packing for an OFBiz shipment: create shipment packages and "
            "package content, select the carrier and route, add tracking "
            "numbers and mark the shipment packed. Delegate here for anything "
            "about boxes, package contents or carriers."
        ),
        system_prompt=PACKING_SYSTEM_PROMPT,
        tools=PACKING_TOOLS,
        skill_files=[
            "./skills/06-packing/06.1-package-create.md",
            "./skills/06-packing/06.2-carrier-route.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
