# subagents/work_agent.py
"""Work subagent - owns Clauses 5.1 / 5.2 of the work-effort spec.

Delegated to by the parent when the user's intent is:
  - create or update a work effort (task / project)
  - assign, schedule or unassign a party
  - link two work efforts with an association
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import WORK_TOOLS
from subagents._common import WORK_SYSTEM_PROMPT
from subagents._factory import build_workeffort_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("work subagent called")
    return build_workeffort_subagent(
        name="work",
        description=(
            "Owns work efforts, tasks and projects: create or update a "
            "work_effort, assign / schedule / unassign a party, link two work "
            "efforts with a work_effort_assoc and read one work effort. Delegate "
            "here for anything about the work-effort record itself."
        ),
        system_prompt=WORK_SYSTEM_PROMPT,
        tools=WORK_TOOLS,
        skill_files=[
            "./skills/05-work/05.1-work-effort-create.md",
            "./skills/05-work/05.2-work-effort-assign.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
