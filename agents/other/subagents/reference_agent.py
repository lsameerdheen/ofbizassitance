# subagents/reference_agent.py
"""Reference subagent - owns Clauses 5.1 / 5.2 of the other-domain spec.

Delegated to by the parent when the user's intent is:
  - look up or create reference data (UOM, geo, enumeration, status types)
  - manage a custom time period or a temporal expression
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import REFERENCE_TOOLS
from subagents._common import REFERENCE_SYSTEM_PROMPT
from subagents._factory import build_other_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("reference subagent called")
    return build_other_subagent(
        name="reference",
        description=(
            "Owns reference data: units of measure and conversions, enumeration "
            "values, status items, custom time periods and temporal expressions, "
            "plus read-only reference lookups. Delegate here for anything about "
            "the reference catalogues themselves."
        ),
        system_prompt=REFERENCE_SYSTEM_PROMPT,
        tools=REFERENCE_TOOLS,
        skill_files=[
            "./skills/05-reference/05.1-reference-lookup.md",
            "./skills/05-reference/05.2-time-period.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
