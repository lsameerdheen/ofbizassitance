# subagents/leave_agent.py
"""Leave subagent - owns Clauses 7.1 / 7.2 of the humanres spec.

Delegated to by the parent when the user's intent is:
  - create, update, approve or reject an employee leave request
  - terminate an employment (termination type + reason)
  - manage the leave and termination catalogues
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import LEAVE_TOOLS
from subagents._common import LEAVE_SYSTEM_PROMPT
from subagents._factory import build_humanres_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("leave subagent called")
    return build_humanres_subagent(
        name="leave",
        description=(
            "Owns leave and termination: create, update, approve or reject an "
            "employee leave request, terminate an employment with a catalogued "
            "type and reason, and manage the leave / termination catalogues. "
            "Delegate here for anything about leave or termination."
        ),
        system_prompt=LEAVE_SYSTEM_PROMPT,
        tools=LEAVE_TOOLS,
        skill_files=[
            "./skills/07-leave/07.1-leave-request.md",
            "./skills/07-leave/07.2-termination.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
