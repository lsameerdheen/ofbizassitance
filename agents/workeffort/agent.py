# agent.py
"""Orchestrator for the OFBiz Work Effort domain agent.

Mirrors ``agents/security/agent.py`` but routes across the three work-effort
subagents: work (create / update / assign / link), time (time entries and
timesheets) and progress (status transitions and reporting). Clauses 8.1 / 8.2
(close and archive a work effort) are owned by the orchestrator itself, so this
module also holds the two closure tools.
"""

from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.work_agent import as_compiled_subagent as work_subagent
from subagents.time_agent import as_compiled_subagent as time_subagent
from subagents.progress_agent import as_compiled_subagent as progress_subagent
from workeffortskills import WorkEffortSkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory
from tools.ofbiz_tools import (
    CLOSURE_TOOLS,
    archive_work_effort,
    close_work_effort,
)

# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_work_effort_id": "the work effort ID (workEffortId)",
    "has_related_work_effort_id": "the second work effort ID for the association",
    "has_party_id": "the person / party ID (partyId)",
    "has_timesheet_id": "the timesheet ID (timesheetId)",
    "has_date_window": "the date window (a from/to date range or a month)",
    "domain": "which area this is about (work, time or progress)",
    "action_verb": "what you want to do (for example: create, assign, log time, approve, report, close)",
}

_DOMAIN_LABELS = {
    "work": "work-effort",
    "time": "time",
    "progress": "progress",
    "router": "request",
}

_ACTION_LABELS = {
    "create_work_effort": "create",
    "update_work_effort": "update",
    "assign_work_effort": "assign",
    "unassign_work_effort": "unassign",
    "link_work_efforts": "link",
    "create_time_entry": "log time against",
    "update_time_entry": "update the time entry for",
    "create_timesheet": "create a timesheet for",
    "approve_timesheet": "approve",
    "update_work_effort_status": "move the status of",
    "report_work_effort": "report on",
    "close_work_effort": "close",
    "archive_work_effort": "archive",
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
        "(work effort, timesheet or party) and, for a report, the date window."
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
            f"I'll connect you with a human work-effort administrator to help you "
            f"{_ACTION_LABELS[action]} {request_phrase}."
        )
    if action:
        return (
            "I'll connect you with a human work-effort administrator to help you "
            f"{_ACTION_LABELS[action]} this request."
        )
    if domain:
        return (
            "I'll connect you with a human work-effort administrator to help with "
            f"{request_phrase}."
        )
    return "I'll connect you with a human work-effort administrator right away."


# ---------------------------------------------------------------------------
# Clause 8.1 / 8.2 - deterministic closure (orchestrator-owned tools)
# ---------------------------------------------------------------------------
_CLOSURE_ACTIONS = ("close_work_effort", "archive_work_effort")


def _closure_gate(decision: RouteDecision, user_text: str) -> dict[str, Any] | None:
    """Return a response dict when the turn must stop before dispatch.

    ``None`` means the turn is not a closure, or the human has confirmed and
    the caller should execute the planned tool.
    """
    if decision.action not in _CLOSURE_ACTIONS:
        return None
    plan = closure_plan(decision.action, user_text)
    if plan.get("needs_work_effort"):
        return {
            "status": "clarification_needed",
            "missing_fields": [_MISSING_FIELD_LABELS["has_work_effort_id"]],
            "user_message": (
                "To close or archive a work effort I need the work effort ID "
                "(workEffortId)."
            ),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_confirmation"):
        args = plan["args"]
        return {
            "status": "approval_required",
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "pending_action": {"tool": plan["tool"], "args": args},
            "user_message": (
                f"Please confirm: {plan['tool'].replace('_', ' ')} "
                f"({args.get('work_effort_id')}). Reply 'confirm' to proceed."
            ),
        }
    return None


async def _execute_closure(decision: RouteDecision, user_text: str) -> dict[str, Any]:
    """Run close_work_effort / archive_work_effort at the orchestrator level."""
    plan = closure_plan(decision.action or "", user_text, approved=True)
    tool = plan.get("tool")
    args = plan.get("args") or {}
    if tool not in ("close_work_effort", "archive_work_effort"):
        return {
            "status": "error",
            "route": decision.route,
            "violations": ["unknown closure tool"],
            "user_message": "I could not resolve the work-effort closure action.",
        }
    fn = close_work_effort if tool == "close_work_effort" else archive_work_effort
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
            "user_message": "The work-effort closure reply failed a guard-rail check.",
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

skill_middleware = WorkEffortSkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,   # one reference file per turn - see workeffortskills.py
)

# Short router prompt - the actual decision was already made by Jev.
ORCHESTRATOR_PROMPT = """
You are an ERP Work Effort orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
   - route == "clarify"  -> ask the user for the listed missing_fields only.
   - route == "escalate" -> reply that a human will follow up; do not call tools.
   - route in {work, time, progress, router}
         -> call exactly ONE subagent via task(<route>, packet) where packet is:
              {"goal": <intent>, "entities": {...}, "skill_file": <path>,
               "approval_required": <bool>}
         -> the subagent returns compact JSON; pass it through.
   - a request to CLOSE (8.1) or ARCHIVE (8.2) a work effort never reaches you
         as a normal turn: the Python layer extracts the workEffortId and runs
         close_work_effort / archive_work_effort only after explicit human
         confirmation. If such a packet does reach you, call the closure tool
         yourself - never task a subagent.

Scope: work efforts (tasks / projects), party assignment and scheduling,
work-effort associations, time entries and timesheets, timesheet approval,
work-effort status transitions, work-effort reporting, closure and archival.

Never forward the full chat history. Only the packet.
Never invent work_effort_id / party_id / timesheet_id / time_entry_id / status_id.
Return opaque IDs and the non-sensitive fields the tools already return; never
copy work-effort names, descriptions, comments, party names or contact details
into the memory digest.
Never create, assign, link, log time, approve a timesheet, move a status, close or
archive without the guard-rail evidence and human confirmation.
R-WE-000 - all writes set approval_required=true.
R-WE-001 - from_date must be earlier than thru_date on every window.
R-WE-002 - a time entry logs more than 0 and at most 24 hours per day per party.
R-WE-003 - an approved timesheet locks its time entries.
R-WE-004 - a work effort cannot return to a terminal status.
R-WE-005 - a work_effort_assoc must not create a cycle.
R-WE-IMM - a completed / cancelled work effort is read-only except a reversal.
The domain document states no business formulas - never invent a computation;
use the values the tools return.
"""


def build_orchestrator(*, redis_cp, quatrant_store):
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=ORCHESTRATOR_PROMPT,
        tools=CLOSURE_TOOLS,   # Clauses 8.1 / 8.2 - orchestrator-owned
        middleware=[skill_middleware],
        # NOTE: memory is a digest string in state, not a file re-hydrated
        # into every subagent. See orchestrate() below.
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        subagents=[
            work_subagent(checkpointer=redis_cp, store=quatrant_store),
            time_subagent(checkpointer=redis_cp, store=quatrant_store),
            progress_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "approve_timesheet": True,       # Clause 6.2 - locks the timesheet
            "close_work_effort": True,       # Clause 8.1 - terminal for the effort
            "archive_work_effort": True,     # Clause 8.2 - archival marker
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

    # Clauses 8.1 / 8.2 - orchestrator-owned, deterministic, approval-gated.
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

    # Clauses 8.1 / 8.2 - orchestrator-owned, deterministic, approval-gated.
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
