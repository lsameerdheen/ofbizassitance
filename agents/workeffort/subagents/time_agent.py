# subagents/time_agent.py
"""Time subagent - owns Clauses 6.1 / 6.2 of the work-effort spec.

Delegated to by the parent when the user's intent is:
  - log or update a time entry against a work effort
  - create, approve or read a timesheet
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import TIME_TOOLS
from subagents._common import TIME_SYSTEM_PROMPT
from subagents._factory import build_workeffort_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("time subagent called")
    return build_workeffort_subagent(
        name="time",
        description=(
            "Owns time entries and timesheets: log or update time against a "
            "work_effort, create a timesheet, approve a timesheet (locking its "
            "entries) and read a timesheet. Delegate here for hours and "
            "timesheet work."
        ),
        system_prompt=TIME_SYSTEM_PROMPT,
        tools=TIME_TOOLS,
        skill_files=[
            "./skills/06-time/06.1-time-entry.md",
            "./skills/06-time/06.2-timesheet-approve.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
