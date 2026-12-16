# subagents/payables_agent.py
"""Payables subagent — owns Clauses 8.1 – 8.3 of OFBiz-P2P-CS-1.0.

Delegated to by the parent when the user's intent is:
  • record a vendor invoice / enter a bill
  • reconcile PO, goods receipt and invoice (3-way match)
  • issue a debit memo for returns, shortages or price differences
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PAYABLES_TOOLS
from subagents._common import PAYABLES_SYSTEM_PROMPT
from subagents._factory import build_p2p_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("payables subagent called")
    return build_p2p_subagent(
        name="payables",
        description=(
            "Owns OFBiz vendor payables: entering a vendor invoice (bill), "
            "running the 3-way match, and issuing debit memos. Delegate here "
            "for anything about what the company owes a supplier. Do NOT "
            "delegate PO creation or goods receipt here."
        ),
        system_prompt=PAYABLES_SYSTEM_PROMPT,
        tools=PAYABLES_TOOLS,
        skill_files=[
            "./skills/08-payables/08.1-vendor-invoice.md",
            "./skills/08-payables/08.2-three-way-match.md",
            "./skills/08-payables/08.3-debit-memo.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
