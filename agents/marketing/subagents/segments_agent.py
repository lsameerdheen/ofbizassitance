# subagents/segments_agent.py
"""Segments subagent - owns Clauses 6.1 / 6.2 of the marketing spec.

Delegated to by the parent when the user's intent is:
  - create or manage a contact list
  - add (consented) parties to a contact list or opt them in
  - create a segment group and attach classifications
  - manage subscriptions and their consent evidence
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import SEGMENTS_TOOLS
from subagents._common import SEGMENTS_SYSTEM_PROMPT
from subagents._factory import build_marketing_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("segments subagent called")
    return build_marketing_subagent(
        name="segments",
        description=(
            "Owns marketing segments: create a contact list, add a consented "
            "party to a list or opt a party in, create a segment group and attach "
            "classifications, create subscriptions, record subscription activity "
            "and consent, and read a list, segment or party's subscriptions. "
            "Delegate here for anything about lists, segments or subscriptions."
        ),
        system_prompt=SEGMENTS_SYSTEM_PROMPT,
        tools=SEGMENTS_TOOLS,
        skill_files=[
            "./skills/06-segments/06.1-contact-list-segment.md",
            "./skills/06-segments/06.2-subscription.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
