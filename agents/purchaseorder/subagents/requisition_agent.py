# subagents/requisition_agent.py
"""Purchase Requisition subagent — owns Clauses 5.1 / 5.2 of OFBiz-P2P-CS-1.0.

Delegated to by the parent when the user's intent is:
  • create an internal purchase requisition
  • approve a requisition for sourcing
  • inspect requisition status / demand
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import REQUISITION_TOOLS
from subagents._common import REQUISITION_SYSTEM_PROMPT
from subagents._factory import build_p2p_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("requisition subagent called")
    return build_p2p_subagent(
        name="requisition",
        description=(
            "Owns the OFBiz purchase requisition flow. Delegate here when the "
            "user wants to raise internal demand, approve a requisition, or "
            "check requisition status. Do NOT delegate PO creation, receiving "
            "or vendor invoices here."
        ),
        system_prompt=REQUISITION_SYSTEM_PROMPT,
        tools=REQUISITION_TOOLS,
        skill_files=[
            "./skills/05-requisition/05.1-requisition-create.md",
            "./skills/05-requisition/05.2-requisition-approve.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
