# subagents/access_agent.py
"""Access subagent - owns Clauses 6.1 / 6.2 of the security spec.

Delegated to by the parent when the user's intent is:
  - assign a user login to a security group
  - change or revoke an existing assignment
  - read the append-only login audit trail
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import ACCESS_TOOLS
from subagents._common import ACCESS_SYSTEM_PROMPT
from subagents._factory import build_security_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("access subagent called")
    return build_security_subagent(
        name="access",
        description=(
            "Owns user-login-to-security-group membership and the login audit "
            "trail: assign a login to a group, change the dates of an "
            "assignment, revoke a group, list a login's groups, and read the "
            "append-only user_login_history. Delegate here for anything about "
            "who has which access or what happened in the login history."
        ),
        system_prompt=ACCESS_SYSTEM_PROMPT,
        tools=ACCESS_TOOLS,
        skill_files=[
            "./skills/06-access/06.1-user-security-group.md",
            "./skills/06-access/06.2-login-history-audit.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
