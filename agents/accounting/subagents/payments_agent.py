# subagents/payments_agent.py
"""Payments subagent — owns Clauses 6.1 / 6.2 of the accounting spec.

Delegated to by the parent when the user's intent is:
  • apply a payment to an invoice
  • settle a received payment
  • cancel / decline a payment
  • inspect payment status and applied amount
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PAYMENT_TOOLS
from subagents._common import PAYMENTS_SYSTEM_PROMPT
from subagents._factory import build_accounting_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("payments subagent called")
    return build_accounting_subagent(
        name="payments",
        description=(
            "Owns the OFBiz payment flow: apply a payment to an invoice, "
            "settle a received payment, cancel or decline a payment, and "
            "inspect payment status. Delegate here for cash application, "
            "outstanding balances and settlement."
        ),
        system_prompt=PAYMENTS_SYSTEM_PROMPT,
        tools=PAYMENT_TOOLS,
        skill_files=[
            "./skills/06-payments/06.1-payment-apply.md",
            "./skills/06-payments/06.2-payment-settle.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
