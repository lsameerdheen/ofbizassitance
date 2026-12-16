# subagents/invoicing_agent.py
"""Invoicing subagent — owns Clauses 5.1 / 5.2 of the accounting spec.

Delegated to by the parent when the user's intent is:
  • create an AP / AR invoice with lines
  • approve or send an invoice
  • void an invoice
  • inspect invoice status / outstanding amount
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import INVOICING_TOOLS
from subagents._common import INVOICING_SYSTEM_PROMPT
from subagents._factory import build_accounting_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("invoicing subagent called")
    return build_accounting_subagent(
        name="invoicing",
        description=(
            "Owns the OFBiz invoice flow (AP purchase invoices and AR sales "
            "invoices): create with lines, approve, send, void and inspect. "
            "Delegate here for anything about an invoice, bill or credit memo "
            "document itself."
        ),
        system_prompt=INVOICING_SYSTEM_PROMPT,
        tools=INVOICING_TOOLS,
        skill_files=[
            "./skills/05-invoicing/05.1-invoice-create.md",
            "./skills/05-invoicing/05.2-invoice-status.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
