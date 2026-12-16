# subagents/progress_agent.py
"""Progress subagent - owns Clauses 7.1 / 7.2 of the work-effort spec.

Delegated to by the parent when the user's intent is:
  - move a work effort through its statuses
  - report on a work effort and its time
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PROGRESS_TOOLS
from subagents._common import PROGRESS_SYSTEM_PROMPT
from subagents._factory import build_workeffort_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("progress subagent called")
    return build_workeffort_subagent(
        name="progress",
        description=(
            "Owns work-effort status transitions and reporting: add a "
            "work_effort_status transition, keep work_effort.current_status_id "
            "in sync, and report on a work_effort with its assignments, status "
            "history and time. Delegate here for progress and status questions."
        ),
        system_prompt=PROGRESS_SYSTEM_PROMPT,
        tools=PROGRESS_TOOLS,
        skill_files=[
            "./skills/07-progress/07.1-work-effort-status.md",
            "./skills/07-progress/07.2-work-effort-report.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
