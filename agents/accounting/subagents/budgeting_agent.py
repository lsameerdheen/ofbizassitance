# subagents/budgeting_agent.py
"""Budgeting subagent — owns Clauses 8.1 / 8.2 of the accounting spec.

Delegated to by the parent when the user's intent is:
  • create, revise or track a budget
  • review budget vs actual (variance / utilisation)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import BUDGETING_TOOLS
from subagents._common import BUDGETING_SYSTEM_PROMPT
from subagents._factory import build_accounting_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("budgeting subagent called")
    return build_accounting_subagent(
        name="budgeting",
        description=(
            "Owns the OFBiz budgeting flow: create a budget with items, revise "
            "it with a review row, and report budget vs actual variance and "
            "utilisation. Delegate here for budgets, plans and spend tracking."
        ),
        system_prompt=BUDGETING_SYSTEM_PROMPT,
        tools=BUDGETING_TOOLS,
        skill_files=[
            "./skills/08-budgeting/08.1-budget-create.md",
            "./skills/08-budgeting/08.2-budget-review.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
