# subagents/web_agent.py
"""Web subagent - owns Clauses 6.1 / 6.2 of the content spec.

Delegated to by the parent when the user's intent is:
  - create or update a web site or web page
  - add a publish point
  - add a web-site path alias
  - inspect a web site and its aliases
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import WEB_TOOLS
from subagents._common import WEB_SYSTEM_PROMPT
from subagents._factory import build_content_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("web subagent called")
    return build_content_subagent(
        name="web",
        description=(
            "Owns web sites and pages: create a web site, create a page from "
            "content, link a publish point, add a unique path alias, and read a "
            "web site with its aliases. Delegate here for anything about the "
            "published web surface."
        ),
        system_prompt=WEB_SYSTEM_PROMPT,
        tools=WEB_TOOLS,
        skill_files=[
            "./skills/06-web/06.1-web-site-page.md",
            "./skills/06-web/06.2-publish-point.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
