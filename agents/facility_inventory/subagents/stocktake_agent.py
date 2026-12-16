# subagents/stocktake_agent.py
"""Stocktake subagent — owns Clauses 7.1 / 7.2 of the facility spec.

Delegated to by the parent when the user's intent is:
  • start a physical inventory count
  • post an inventory item variance
  • change an inventory item status
  • create a temporary inventory reservation
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import STOCKTAKE_TOOLS
from subagents._common import STOCKTAKE_SYSTEM_PROMPT
from subagents._factory import build_facility_inventory_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("stocktake subagent called")
    return build_facility_inventory_subagent(
        name="stocktake",
        description=(
            "Owns physical inventory and item status: start a count, post a "
            "variance against a physical inventory, change an inventory item "
            "status and create a temporary reservation. Delegate here for "
            "anything about counting, variance or item status."
        ),
        system_prompt=STOCKTAKE_SYSTEM_PROMPT,
        tools=STOCKTAKE_TOOLS,
        skill_files=[
            "./skills/07-stocktake/07.1-physical-inventory.md",
            "./skills/07-stocktake/07.2-inventory-status.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
