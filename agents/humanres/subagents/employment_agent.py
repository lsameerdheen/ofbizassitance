# subagents/employment_agent.py
"""Employment subagent - owns Clauses 5.1 / 5.2 of the humanres spec.

Delegated to by the parent when the user's intent is:
  - create or update an employment relationship
  - manage positions and position fulfillment
  - manage pay grades, salary steps and pay history
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import EMPLOYMENT_TOOLS
from subagents._common import EMPLOYMENT_SYSTEM_PROMPT
from subagents._factory import build_humanres_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("employment subagent called")
    return build_humanres_subagent(
        name="employment",
        description=(
            "Owns employment relationships: create or update an employment, "
            "manage positions and position fulfillment, and manage pay grades, "
            "salary steps and pay history. Delegate here for anything about the "
            "employment, position or pay record itself."
        ),
        system_prompt=EMPLOYMENT_SYSTEM_PROMPT,
        tools=EMPLOYMENT_TOOLS,
        skill_files=[
            "./skills/05-employment/05.1-employment-create.md",
            "./skills/05-employment/05.2-pay-grade-history.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
