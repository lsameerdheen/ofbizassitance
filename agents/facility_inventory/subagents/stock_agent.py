# subagents/stock_agent.py
"""Stock subagent — owns Clauses 6.1 / 6.2 of the facility spec.

Delegated to by the parent when the user's intent is:
  • record an inventory item (lot / serial / container)
  • post an inventory item quantity detail
  • transfer inventory between facilities
  • inspect an inventory item
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import STOCK_TOOLS
from subagents._common import STOCK_SYSTEM_PROMPT
from subagents._factory import build_facility_inventory_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("stock subagent called")
    return build_facility_inventory_subagent(
        name="stock",
        description=(
            "Owns inventory items and stock movement: record a lot / serial / "
            "container item, post an on-hand detail, transfer stock between "
            "facilities and read an item with its status history. Delegate here "
            "for anything about inventory items or transfers."
        ),
        system_prompt=STOCK_SYSTEM_PROMPT,
        tools=STOCK_TOOLS,
        skill_files=[
            "./skills/06-stock/06.1-inventory-item-create.md",
            "./skills/06-stock/06.2-inventory-transfer.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
