# subagents/contact_agent.py
"""Contact subagent - owns Clauses 6.1 / 6.2 of the party spec.

Delegated to by the parent when the user's intent is:
  - manage contact mechanisms (email / phone / postal address)
  - manage party relationships
  - inspect a party's contacts
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import CONTACT_TOOLS
from subagents._common import CONTACT_SYSTEM_PROMPT
from subagents._factory import build_party_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("contact subagent called")
    return build_party_subagent(
        name="contact",
        description=(
            "Owns contact mechanisms and relationships: add an email, phone or "
            "postal address, link it to a party with a purpose, create a party "
            "relationship and read a party's contacts and relationships. "
            "Delegate here for anything about reaching a party or relating two "
            "parties."
        ),
        system_prompt=CONTACT_SYSTEM_PROMPT,
        tools=CONTACT_TOOLS,
        skill_files=[
            "./skills/06-contact/06.1-contact-mech.md",
            "./skills/06-contact/06.2-party-relationship.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
