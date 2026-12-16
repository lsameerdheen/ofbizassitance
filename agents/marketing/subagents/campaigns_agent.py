# subagents/campaigns_agent.py
"""Campaigns subagent - owns Clauses 5.1 / 5.2 of the marketing spec.

Delegated to by the parent when the user's intent is:
  - create or update a marketing campaign
  - manage campaign roles, prices and promotions
  - inspect a campaign with its roles, prices, promos and tracking codes
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import CAMPAIGNS_TOOLS
from subagents._common import CAMPAIGNS_SYSTEM_PROMPT
from subagents._factory import build_marketing_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("campaigns subagent called")
    return build_marketing_subagent(
        name="campaigns",
        description=(
            "Owns marketing campaigns: create or update a campaign, attach party "
            "roles, price rules and promotions, and read a campaign with its "
            "roles, prices, promos, contact lists and tracking codes. Delegate "
            "here for anything about the campaign record itself."
        ),
        system_prompt=CAMPAIGNS_SYSTEM_PROMPT,
        tools=CAMPAIGNS_TOOLS,
        skill_files=[
            "./skills/05-campaigns/05.1-campaign-create.md",
            "./skills/05-campaigns/05.2-campaign-roles.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
