# subagents/documents_agent.py
"""Documents subagent - owns Clauses 6.1 / 6.2 of the other-domain spec.

Delegated to by the parent when the user's intent is:
  - manage a note, document, document attribute or deliverable
  - manage a service / job configuration or an entity-sync configuration
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import DOCUMENTS_TOOLS
from subagents._common import DOCUMENTS_SYSTEM_PROMPT
from subagents._factory import build_other_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("documents subagent called")
    return build_other_subagent(
        name="documents",
        description=(
            "Owns notes, documents and document attributes, deliverables, "
            "service / job configuration and entity-sync configuration. "
            "Delegate here for anything about attaching documentation or "
            "changing how the ERP runs scheduled work."
        ),
        system_prompt=DOCUMENTS_SYSTEM_PROMPT,
        tools=DOCUMENTS_TOOLS,
        skill_files=[
            "./skills/06-documents/06.1-note-document.md",
            "./skills/06-documents/06.2-service-config.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
