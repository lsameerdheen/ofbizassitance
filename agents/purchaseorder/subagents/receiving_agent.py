# subagents/receiving_agent.py
"""Receiving subagent — owns Clauses 7.1 / 7.2 of OFBiz-P2P-CS-1.0.

Delegated to by the parent when the user's intent is:
  • record a goods receipt (GR / GRN) against a PO
  • return defective or incorrect goods to a vendor (RTV)
  • inspect a receipt
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import RECEIVING_TOOLS
from subagents._common import RECEIVING_SYSTEM_PROMPT
from subagents._factory import build_p2p_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("receiving subagent called")
    return build_p2p_subagent(
        name="receiving",
        description=(
            "Owns OFBiz goods receipt and return-to-vendor. Delegate here to "
            "record the arrival of inventory or services against a PO, or to "
            "return rejected goods to the supplier. Do NOT delegate PO "
            "creation or vendor invoice entry here."
        ),
        system_prompt=RECEIVING_SYSTEM_PROMPT,
        tools=RECEIVING_TOOLS,
        skill_files=[
            "./skills/07-receiving/07.1-goods-receipt.md",
            "./skills/07-receiving/07.2-vendor-return.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
