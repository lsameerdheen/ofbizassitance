# subagents/ledger_agent.py
"""Ledger subagent — owns Clauses 7.1 / 7.2 of the accounting spec.

Delegated to by the parent when the user's intent is:
  • post a balanced double-entry GL transaction
  • reconcile a financial account against a GL account
  • inspect a GL account balance
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import LEDGER_TOOLS
from subagents._common import LEDGER_SYSTEM_PROMPT
from subagents._factory import build_accounting_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("ledger subagent called")
    return build_accounting_subagent(
        name="ledger",
        description=(
            "Owns the OFBiz general ledger: post a balanced double-entry "
            "acctg_trans with entries, reconcile a financial account "
            "(gl_reconciliation), and read GL account balances. Delegate here "
            "for journal entries, debits/credits and reconciliation."
        ),
        system_prompt=LEDGER_SYSTEM_PROMPT,
        tools=LEDGER_TOOLS,
        skill_files=[
            "./skills/07-ledger/07.1-gl-post.md",
            "./skills/07-ledger/07.2-fin-account-reconcile.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
