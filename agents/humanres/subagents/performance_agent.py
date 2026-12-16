# subagents/performance_agent.py
"""Performance subagent - owns Clauses 6.1 / 6.2 of the humanres spec.

Delegated to by the parent when the user's intent is:
  - create a performance review or add review items
  - assign or request training, approve / reject a training request
  - inspect a performance review or a party's training records
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PERFORMANCE_TOOLS
from subagents._common import PERFORMANCE_SYSTEM_PROMPT
from subagents._factory import build_humanres_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("performance subagent called")
    return build_humanres_subagent(
        name="performance",
        description=(
            "Owns performance reviews and training: create a review, add review "
            "items with catalogued ratings, assign or request training, approve "
            "or reject a training request, and read a review or training record. "
            "Delegate here for anything about performance or training."
        ),
        system_prompt=PERFORMANCE_SYSTEM_PROMPT,
        tools=PERFORMANCE_TOOLS,
        skill_files=[
            "./skills/06-performance/06.1-perf-review.md",
            "./skills/06-performance/06.2-person-training.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
