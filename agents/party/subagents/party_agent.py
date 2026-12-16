# subagents/party_agent.py
"""Party subagent - owns Clauses 5.1 / 5.2 of the party spec.

Delegated to by the parent when the user's intent is:
  - create a person / organisation / group
  - manage party roles and classifications
  - record a party identification
  - inspect a party
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PARTY_TOOLS
from subagents._common import PARTY_SYSTEM_PROMPT
from subagents._factory import build_party_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("party subagent called")
    return build_party_subagent(
        name="party",
        description=(
            "Owns party master data: create a person, organisation or group, "
            "assign roles and classifications, record identifications, update a "
            "party and read a party with its roles, contacts and relationships. "
            "Delegate here for anything about the party record itself."
        ),
        system_prompt=PARTY_SYSTEM_PROMPT,
        tools=PARTY_TOOLS,
        skill_files=[
            "./skills/05-party/05.1-party-create.md",
            "./skills/05-party/05.2-party-roles.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
