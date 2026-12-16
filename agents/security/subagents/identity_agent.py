# subagents/identity_agent.py
"""Identity subagent - owns Clauses 5.1 / 5.2 of the security spec.

Delegated to by the parent when the user's intent is:
  - create or update a user login
  - create or maintain a security group
  - maintain the security-permission catalogue and grant permissions to groups
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import IDENTITY_TOOLS
from subagents._common import IDENTITY_SYSTEM_PROMPT
from subagents._factory import build_security_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("identity subagent called")
    return build_security_subagent(
        name="identity",
        description=(
            "Owns user logins, security groups and the permission catalogue: "
            "create or update a user_login, create or maintain a security_group, "
            "create a catalogued security_permission and grant it to a group. "
            "Delegate here for anything about the login, group or permission "
            "record itself."
        ),
        system_prompt=IDENTITY_SYSTEM_PROMPT,
        tools=IDENTITY_TOOLS,
        skill_files=[
            "./skills/05-identity/05.1-user-login-create.md",
            "./skills/05-identity/05.2-security-group.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
