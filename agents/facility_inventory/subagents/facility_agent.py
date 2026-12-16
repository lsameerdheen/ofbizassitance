# subagents/facility_agent.py
"""Facility subagent — owns Clauses 5.1 / 5.2 of the facility spec.

Delegated to by the parent when the user's intent is:
  • create a facility / warehouse / location
  • manage facility contacts
  • record the facility calendar
  • inspect a facility
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import FACILITY_TOOLS
from subagents._common import FACILITY_SYSTEM_PROMPT
from subagents._factory import build_facility_inventory_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("facility subagent called")
    return build_facility_inventory_subagent(
        name="facility",
        description=(
            "Owns facility master data: create a facility, warehouse, plant or "
            "location, attach facility contacts and calendar entries, and read a "
            "facility with its locations and attributes. Delegate here for "
            "anything about facilities themselves."
        ),
        system_prompt=FACILITY_SYSTEM_PROMPT,
        tools=FACILITY_TOOLS,
        skill_files=[
            "./skills/05-facility/05.1-facility-create.md",
            "./skills/05-facility/05.2-facility-contact.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
