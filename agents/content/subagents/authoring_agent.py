# subagents/authoring_agent.py
"""Authoring subagent - owns Clauses 5.1 / 5.2 of the content spec.

Delegated to by the parent when the user's intent is:
  - create content or a data resource
  - associate / version content
  - run the content approval workflow
  - inspect a content record
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import AUTHORING_TOOLS
from subagents._common import AUTHORING_SYSTEM_PROMPT
from subagents._factory import build_content_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("authoring subagent called")
    return build_content_subagent(
        name="authoring",
        description=(
            "Owns content authoring and approval: create content or a data "
            "resource, associate content, record a content approval, and read a "
            "content record. Delegate here for anything about the content record "
            "itself or its approval state."
        ),
        system_prompt=AUTHORING_SYSTEM_PROMPT,
        tools=AUTHORING_TOOLS,
        skill_files=[
            "./skills/05-authoring/05.1-content-create.md",
            "./skills/05-authoring/05.2-content-approval.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
