# subagents/lookup_agent.py
"""Lookup subagent - owns Clause 7.1 of the other-domain spec.

Strictly read-only. The parent delegates here for a cross-domain
``performFind`` search; the tool group contains no write tool at all.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import LOOKUP_TOOLS
from subagents._common import LOOKUP_SYSTEM_PROMPT
from subagents._factory import build_other_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("lookup subagent called")
    return build_other_subagent(
        name="lookup",
        description=(
            "Strictly read-only cross-domain search with performFind. Delegate "
            "here to find records in any table; never delegate a write to it, "
            "because its tool group contains no write service."
        ),
        system_prompt=LOOKUP_SYSTEM_PROMPT,
        tools=LOOKUP_TOOLS,
        skill_files=[
            "./skills/07-lookup/07.1-perform-find.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
