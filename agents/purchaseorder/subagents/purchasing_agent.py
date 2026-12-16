# subagents/purchasing_agent.py
"""Purchasing subagent — owns Clauses 6.1 – 6.4 of OFBiz-P2P-CS-1.0.

Delegated to by the parent when the user's intent is:
  • convert an approved requisition into a purchase order
  • create a purchase order
  • amend / revise an open purchase order
  • cancel a purchase order or line item
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PURCHASING_TOOLS
from subagents._common import PURCHASING_SYSTEM_PROMPT
from subagents._factory import build_p2p_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("purchasing subagent called")
    return build_p2p_subagent(
        name="purchasing",
        description=(
            "Owns the OFBiz purchase order lifecycle: convert an approved "
            "requisition, create a PO, amend an open PO, or cancel a PO/line. "
            "Do NOT delegate requisition approval, goods receipt or invoice "
            "entry here."
        ),
        system_prompt=PURCHASING_SYSTEM_PROMPT,
        tools=PURCHASING_TOOLS,
        skill_files=[
            "./skills/06-purchase-order/06.1-requisition-to-po.md",
            "./skills/06-purchase-order/06.2-po-create.md",
            "./skills/06-purchase-order/06.3-po-amend.md",
            "./skills/06-purchase-order/06.4-po-cancel.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
