# subagents/vendor_agent.py
"""Vendor subagent - owns Clauses 7.1 / 7.2 of the party spec.

Delegated to by the parent when the user's intent is:
  - onboard a vendor / supplier
  - rate a supplier and set its preference
  - inspect a supplier profile
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import VENDOR_TOOLS
from subagents._common import VENDOR_SYSTEM_PROMPT
from subagents._factory import build_party_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("vendor subagent called")
    return build_party_subagent(
        name="vendors",
        description=(
            "Owns vendor and supplier data: onboard a party as a supplier, link "
            "the supplier product, rate a supplier, set supplier preference and "
            "read a supplier profile. Delegate here for anything about vendors, "
            "suppliers or supplier ratings."
        ),
        system_prompt=VENDOR_SYSTEM_PROMPT,
        tools=VENDOR_TOOLS,
        skill_files=[
            "./skills/07-vendors/07.1-vendor-onboard.md",
            "./skills/07-vendors/07.2-supplier-rating.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
