# subagents/opportunities_agent.py
"""Opportunities subagent - owns Clauses 7.1 / 7.2 of the marketing spec.

Delegated to by the parent when the user's intent is:
  - create or track a sales opportunity (stage / history)
  - create or manage tracking codes, orders and visits
  - inspect an opportunity with its roles, history and tracking codes
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import OPPORTUNITIES_TOOLS
from subagents._common import OPPORTUNITIES_SYSTEM_PROMPT
from subagents._factory import build_marketing_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("opportunities subagent called")
    return build_marketing_subagent(
        name="opportunities",
        description=(
            "Owns sales opportunities and tracking codes: create a sales "
            "opportunity, move it to a verified stage, create stages, create "
            "tracking codes, attribute orders and record visits, and read an "
            "opportunity with its roles, history and tracking codes. Delegate "
            "here for anything about opportunities or tracking."
        ),
        system_prompt=OPPORTUNITIES_SYSTEM_PROMPT,
        tools=OPPORTUNITIES_TOOLS,
        skill_files=[
            "./skills/07-opportunities/07.1-sales-opportunity.md",
            "./skills/07-opportunities/07.2-tracking-code.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
