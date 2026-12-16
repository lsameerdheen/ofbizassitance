# subagents/survey_agent.py
"""Survey subagent - owns Clauses 7.1 / 7.2 of the content spec.

Delegated to by the parent when the user's intent is:
  - define a survey and its questions / options
  - record a survey response and its answers
  - inspect a survey or a response
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import SURVEY_TOOLS
from subagents._common import SURVEY_SYSTEM_PROMPT
from subagents._factory import build_content_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("survey subagent called")
    return build_content_subagent(
        name="survey",
        description=(
            "Owns surveys: create a survey, add questions and question options, "
            "record a response with inline answers, and read a survey or "
            "response. Delegate here for anything about survey definitions or "
            "collected responses."
        ),
        system_prompt=SURVEY_SYSTEM_PROMPT,
        tools=SURVEY_TOOLS,
        skill_files=[
            "./skills/07-survey/07.1-survey-define.md",
            "./skills/07-survey/07.2-survey-response.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
