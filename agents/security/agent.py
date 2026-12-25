# agent.py
"""Orchestrator for the OFBiz Security domain agent.

Mirrors ``agents/humanres/agent.py`` but routes across the two security
subagents: identity (logins, groups, permission catalogue) and access
(user-to-group membership, audit trail). Clauses 7.1 / 7.2 (login deactivation
and audit-log snapshot) are owned by the orchestrator itself, so this module
also holds the two closure tools.
"""

from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.identity_agent import as_compiled_subagent as identity_subagent
from subagents.access_agent import as_compiled_subagent as access_subagent
from securityskills import SecuritySkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory
from tools.ofbiz_tools import (
    CLOSURE_TOOLS,
    archive_audit_log,
    deactivate_login,
)

# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_user_login_id": "the user login ID (userLoginId)",
    "has_party_id": "the person / party ID (partyId)",
    "has_group_id": "the security group ID (groupId)",
    "has_permission_id": "the security permission ID (permissionId)",
    "has_audit_window": "the audit window (a from/to date range, a month, or 'last N days')",
    "domain": "which area this is about (identity or access)",
    "action_verb": "what you want to do (for example: create, assign, revoke, audit, deactivate)",
}

_DOMAIN_LABELS = {
    "identity": "identity",
    "access": "access",
    "router": "request",
}

_ACTION_LABELS = {
    "create_user_login": "create a login for",
    "update_user_login": "update the security settings of",
    "create_security_group": "create",
    "update_security_group": "update",
    "create_security_permission": "create",
    "create_security_group_permission": "grant a permission to",
    "assign_user_security_group": "assign a group to",
    "remove_user_security_group": "revoke the group assignment of",
    "audit_user_login_history": "audit the login history of",
    "deactivate_login": "deactivate",
    "archive_audit_log": "snapshot the audit log",
    "read": "check",
    "update": "update",
    "escalate": "escalate",
    "explain": "explain",
}


def _clarify_user_message(decision: RouteDecision) -> tuple[str, list[str]]:
    """Build a user-facing clarification prompt from a RouteDecision.

    Never surfaces internal field keys. Uses the identified domain/action when
    available so the user gets context, and only asks for domain/action when the
    decision could not resolve them.
    """
    domain = decision.domain if decision.domain in _DOMAIN_LABELS else None
    action = decision.action if decision.action in _ACTION_LABELS else None

    # Drop domain/action asks when the decision already identified them.
    missing = [
        f for f in decision.missing_fields
        if not ((f == "domain" and domain) or (f == "action_verb" and action))
    ]

    labels: list[str] = []
    for field in missing:
        label = _MISSING_FIELD_LABELS.get(field)
        if label:
            labels.append(label)

    if labels:
        need = ", ".join(labels)
        if domain and action:
            msg = f"To {_ACTION_LABELS[action]} this {_DOMAIN_LABELS[domain]} record, I need {need}."
        elif domain:
            msg = f"For this {_DOMAIN_LABELS[domain]} request, I need {need}."
        else:
            msg = f"I need {need}."
        return msg, labels

    if domain and action:
        return (
            f"I understand you want to {_ACTION_LABELS[action]} a {_DOMAIN_LABELS[domain]} record, "
            "but I need a bit more detail to proceed. Please clarify what you need."
        ), []
    if domain:
        return (
            f"I understand this is a {_DOMAIN_LABELS[domain]} request, but I need a bit more detail. "
            "Please clarify what you want to do and include any relevant ID."
        ), []
    return (
        "Could you clarify what you need help with? Please include the relevant ID "
        "(user login, security group or permission) and, for an audit, the date window."
    ), []


def _escalate_user_message(decision: RouteDecision) -> str:
    """Build a user-facing escalation message with identified domain/action context."""
    domain = decision.domain if decision.domain in _DOMAIN_LABELS else None
    action = (
        decision.action
        if decision.action in _ACTION_LABELS and decision.action != "escalate"
        else None
    )
    request_phrase = (
        "this request"
        if domain in (None, "router")
        else f"this {_DOMAIN_LABELS[domain]} request"
    )
    if domain and action:
        return (
            f"I'll connect you with a human security administrator to help you "
            f"{_ACTION_LABELS[action]} {request_phrase}."
        )
    if action:
        return (
            "I'll connect you with a human security administrator to help you "
            f"{_ACTION_LABELS[action]} this request."
        )
    if domain:
        return (
            "I'll connect you with a human security administrator to help with "
            f"{request_phrase}."
        )
    return "I'll connect you with a human security administrator right away."


# ---------------------------------------------------------------------------
# Clause 7.1 / 7.2 - deterministic closure (orchestrator-owned tools)
# ---------------------------------------------------------------------------
_CLOSURE_ACTIONS = ("deactivate_login", "archive_audit_log")


def _closure_gate(decision: RouteDecision, user_text: str) -> dict[str, Any] | None:
    """Return a response dict when the turn must stop before dispatch.

    ``None`` means the turn is not a closure, or the human has confirmed and
    the caller should execute the planned tool.
    """
    if decision.action not in _CLOSURE_ACTIONS:
        return None
    plan = closure_plan(decision.action, user_text)
    if plan.get("needs_login"):
        return {
            "status": "clarification_needed",
            "missing_fields": [_MISSING_FIELD_LABELS["has_user_login_id"]],
            "user_message": (
                "To deactivate a login I need the user login ID (userLoginId)."
            ),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_window"):
        return {
            "status": "clarification_needed",
            "missing_fields": [_MISSING_FIELD_LABELS["has_audit_window"]],
            "user_message": (
                "To snapshot the audit log I need the window - a from/to date "
                "range, a month (e.g. 2026-11), or 'last 30 days'."
            ),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_confirmation"):
        args = plan["args"]
        target = (
            args.get("user_login_id")
            or f"{args.get('from_date')}..{args.get('thru_date')}"
        )
        return {
            "status": "approval_required",
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "pending_action": {"tool": plan["tool"], "args": args},
            "user_message": (
                f"Please confirm: {plan['tool'].replace('_', ' ')} ({target}). "
                "Reply 'confirm' to proceed."
            ),
        }
    return None


async def _execute_closure(decision: RouteDecision, user_text: str) -> dict[str, Any]:
    """Run deactivate_login / archive_audit_log at the orchestrator level."""
    plan = closure_plan(decision.action or "", user_text, approved=True)
    tool = plan.get("tool")
    args = plan.get("args") or {}
    if tool not in ("deactivate_login", "archive_audit_log"):
        return {
            "status": "error",
            "route": decision.route,
            "violations": ["unknown closure tool"],
            "user_message": "I could not resolve the security closure action.",
        }
    fn = deactivate_login if tool == "deactivate_login" else archive_audit_log
    try:
        reply = await fn(**args)
    except Exception as exc:  # ToolException surfaces the business reason
        return {
            "status": "error",
            "route": decision.route,
            "violations": [str(exc)],
            "user_message": f"{tool} failed: {exc}",
        }
    ok, violations = verify(reply)
    if not ok:
        return {
            "status": "error",
            "route": decision.route,
            "violations": violations,
            "user_message": "The security closure reply failed a guard-rail check.",
            "raw_reply": reply,
        }
    return {"status": "success", "route": decision.route, "reply": reply}


SUPER_MODEL = ChatLiteLLM(
    custom_llm_provider="openai",
    model="lms-nvidia-nims",
    api_base="http://localhost:4000/v1",
    api_key="sk-1234567890",
    temperature=0,
    timeout=3600,
)

SIMPLE_MODEL = ChatLiteLLM(
    custom_llm_provider="openai",
    model="lms-gemma-4-12b",  # <--- Use the slash format required by LiteLLM
    api_base="http://localhost:4000",
    api_key="sk-1234567890",
    temperature=0,
)

skill_middleware = SecuritySkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,   # one reference file per turn - see securityskills.py
)

# Short router prompt - the actual decision was already made by Jev.
ORCHESTRATOR_PROMPT = """
You are an ERP Security orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
   - route == "clarify"  -> ask the user for the listed missing_fields only.
   - route == "escalate" -> reply that a human will follow up; do not call tools.
   - route in {identity, access, router}
         -> call exactly ONE subagent via task(<route>, packet) where packet is:
              {"goal": <intent>, "entities": {...}, "skill_file": <path>,
               "approval_required": <bool>}
         -> the subagent returns compact JSON; pass it through.
   - a request to DEACTIVATE a login (7.1) or SNAPSHOT the audit log (7.2) never
         reaches you as a normal turn: the Python layer extracts the login /
         window and runs deactivate_login / archive_audit_log only after explicit
         human confirmation. If such a packet does reach you, call the closure
         tool yourself - never task a subagent.

Scope: user logins (create, security settings, deactivate), security groups and
the security-permission catalogue, user-login-to-security-group membership,
access revocation, the append-only user_login_history audit trail, and read-only
audit snapshots.

Never forward the full chat history. Only the packet.
Never invent user_login_id / group_id / permission_id.
Credentials are never echoed: no passwords, password hints or session data - not
even hashed. Return opaque IDs and only the non-credential fields the tools
already redact.
Never create a login, a group or a permission, grant a permission, assign or
revoke a group, or deactivate a login, without the guard-rail evidence and human
confirmation.
R-SEC-000 - all writes set approval_required=true.
R-SEC-001 - user_login_id is unique; never create a duplicate login.
R-SEC-002 - a login needs at least one active security group before it can be
            enabled, and an enabled login must keep at least one.
R-SEC-003 - a group-permission grant must reference a catalogued permission.
R-SEC-004 - deactivation sets enabled='N'; the user_login row is never deleted.
R-SEC-005 - user_login_history is append-only; never update, rewrite or delete it.
R-SEC-006 - a single turn must not both change permissions / group membership and
            read the audit trail (segregation of duties).
R-SEC-IMM - a disabled login is read-only except via an approved reversal.
The domain document states no business formulas - never invent a computation;
use the values the tools return.
"""


def build_orchestrator(*, redis_cp, quatrant_store):
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=ORCHESTRATOR_PROMPT,
        tools=CLOSURE_TOOLS,   # Clauses 7.1 / 7.2 - orchestrator-owned
        middleware=[skill_middleware],
        # NOTE: memory is a digest string in state, not a file re-hydrated
        # into every subagent. See orchestrate() below.
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        subagents=[
            identity_subagent(checkpointer=redis_cp, store=quatrant_store),
            access_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "assign_user_security_group": True,  # access change - needs a human
            "deactivate_login": True,            # Clause 7.1 - terminal for the login
            "archive_audit_log": True,           # Clause 7.2 - reads the audit trail
        },
    )


# ---------------------------------------------------------------------------
# Turn-level entry point
# ---------------------------------------------------------------------------
def orchestrate(
    user_text: str,
    *,
    memory_digest: str = "",
    agent: Any,
    thread_id: str,
) -> dict[str, Any]:
    """
    1. Ask Jev one System One request -> RouteDecision.
    2. Short-circuit for clarify / escalate.
    3. Otherwise dispatch a compact packet to the chosen subagent.
    4. Verify the subagent reply against cheap guard-rails.
    """
    decision: RouteDecision = decide(user_text, memory_digest)

    if decision.route == "clarify":
        user_message, missing = _clarify_user_message(decision)
        return {
            "status": "clarification_needed",
            "missing_fields": missing,
            "user_message": user_message,
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }

    if decision.route == "escalate":
        return {
            "status": "escalated",
            "user_message": _escalate_user_message(decision),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }

    # Clauses 7.1 / 7.2 - orchestrator-owned, deterministic, approval-gated.
    if decision.action in _CLOSURE_ACTIONS:
        gate = _closure_gate(decision, user_text)
        if gate is not None:
            return gate
        return asyncio.run(_execute_closure(decision, user_text))

    packet = {
        "goal": user_text,
        "entities": {},  # filled from entity extraction if you enable it later
        "skill_file": decision.skill_file,
        "approval_required": decision.approval_required,
    }
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke(
        {
            "messages": [{"role": "user", "content": str(packet)}],
            "route": decision.route,
            "level": decision.level,
            "priority": decision.priority,
            "memory_digest": memory_digest,
        },
        config=config,
    )

    reply = _extract_reply(result)
    ok, violations = verify(reply)
    if not ok:
        return {
            "status": "error",
            "route": decision.route,
            "violations": violations,
            "user_message": "The specialist reply failed a guard-rail check.",
            "raw_reply": reply,
        }
    return {"status": "success", "route": decision.route, "reply": reply, "memory_digest": memory_digest}


def _extract_reply(result: dict[str, Any]) -> dict[str, Any]:
    """Pull the subagent's compact JSON out of the LangGraph result."""
    msgs = result.get("messages", [])
    for m in reversed(msgs):
        content = getattr(m, "content", None) or (m.get("content") if isinstance(m, dict) else None)
        if isinstance(content, str) and content.lstrip().startswith("{"):
            import json
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                continue
    return {}


async def orchestrate_async(
    user_text: str,
    *,
    memory_digest: str = "",
    agent: Any,
    thread_id: str,
    ofbiz_token: str = "",
) -> dict:
    """
    Async wrapper used by the agent pool.
    - Runs Jev in a thread (processRequest is sync/blocking).
    - Short-circuits clarify / escalate without touching the agent.
    - Dispatches a compact packet to the compiled deep agent.
    """
    decision: RouteDecision = await asyncio.to_thread(
        decide, user_text, memory_digest
    )
    decision_dict = asdict(decision)
    # compress_memory is a coroutine function - await it directly. Passing it to
    # asyncio.to_thread would return a coroutine object and fail to unpack.
    new_digest, memory_md = await compress_memory(
        memory_digest,
        user_text,
        decision_dict,
        reply=None,
        thread_id=thread_id,
    )
    if decision.route == "clarify":
        user_message, missing = _clarify_user_message(decision)
        return {
            "status": "clarification_needed",
            "missing_fields": missing,
            "user_message": user_message,
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "memory_digest": new_digest,
            "memory_md": memory_md,        # optional - for tracing / UI display
        }

    if decision.route == "escalate":
        return {
            "status": "escalated",
            "user_message": _escalate_user_message(decision),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "memory_digest": new_digest,
            "memory_md": memory_md,        # optional - for tracing / UI display
        }

    # Clauses 7.1 / 7.2 - orchestrator-owned, deterministic, approval-gated.
    if decision.action in _CLOSURE_ACTIONS:
        gate = _closure_gate(decision, user_text)
        if gate is not None:
            gate["memory_digest"] = new_digest
            gate["memory_md"] = memory_md
            return gate
        result = await _execute_closure(decision, user_text)
        result["memory_digest"] = new_digest
        result["memory_md"] = memory_md
        return result

    packet = {
        "goal": user_text,
        "entities": {},
        "skill_file": decision.skill_file,
        "approval_required": decision.approval_required,
    }

    cfg = {
        "configurable": {"thread_id": thread_id},
        "ofbiz_token": ofbiz_token,
    }
    result = await agent.ainvoke(
        {
            "messages": [{"role": "user", "content": str(packet)}],
            "route": decision.route,
            "level": decision.level,
            "priority": decision.priority,
            "memory_digest": memory_digest,
            "memory_md": memory_md,        # optional - for tracing / UI display,
        },
        config=cfg,
        context={"user_id": thread_id},
    )

    reply = _extract_reply(result)
    ok, violations = verify(reply)
    if not ok:
        return {
            "status": "error",
            "route": decision.route,
            "violations": violations,
            "user_message": "The specialist reply failed a guard-rail check.",
            "raw_reply": reply,
            "memory_digest": new_digest,
            "memory_md": memory_md,        # optional - for tracing / UI display
        }

    return {"status": "success", "route": decision.route, "reply": reply, "memory_digest": new_digest}
