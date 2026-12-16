# subagents/assets_agent.py
"""Fixed Assets subagent — owns Clause 9.1 of the accounting spec.

Delegated to by the parent when the user's intent is:
  • register a fixed asset
  • depreciate a fixed asset
  • inspect an asset, its maintenance records and standard costs
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import ASSET_TOOLS
from subagents._common import ASSETS_SYSTEM_PROMPT
from subagents._factory import build_accounting_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("assets subagent called")
    return build_accounting_subagent(
        name="assets",
        description=(
            "Owns the OFBiz fixed-asset register: create a fixed asset, "
            "depreciate it, and read the asset with its maintenance and "
            "standard-cost rows. Delegate here for depreciation schedules and "
            "asset registers."
        ),
        system_prompt=ASSETS_SYSTEM_PROMPT,
        tools=ASSET_TOOLS,
        skill_files=[
            "./skills/09-assets/09.1-fixed-asset.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
