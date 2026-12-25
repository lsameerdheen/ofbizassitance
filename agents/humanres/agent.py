# agent.py
"""Orchestrator for the OFBiz Human Resources domain agent.

Mirrors ``agents/marketing/agent.py`` but routes across the three humanres
subagents: employment, performance and leave. Clauses 8.1 / 8.2 (payroll-period
close / HR record archive) are owned by the orchestrator itself, so this module
also holds the two closure tools.
"""

from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.employment_agent import as_compiled_subagent as employment_subagent
from subagents.performance_agent import as_compiled_subagent as performance_subagent
from subagents.leave_agent import as_compiled_subagent as leave_subagent
from humanresskills import HumanresSkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory
from tools.ofbiz_tools import (
    CLOSURE_TOOLS,
    archive_hr_record,
    close_payroll_period,
)

# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_party_id": "the employee / party ID (e.g. partyId)",
    "has_empl_position_id": "the position ID (emplPositionId)",
    "has_pay_grade_id": "the pay grade ID (payGradeId)",
    "has_perf_review_id": "the performance review ID (perfReviewId)",
    "has_training_request_id": "the training request ID (trainingRequestId)",
    "has_leave_type_id": "the leave type ID (leaveTypeId)",
    "has_period": "the payroll period (a month, or a from/to date range)",
    "record_type": "which records to archive (pay history, leave, training)",
    "domain": "which area this is about (employment, performance, or leave)",
    "action_verb": "what you want to do (for example: create, update, approve, terminate)",
}

_DOMAIN_LABELS = {
    "employment": "employment",
    "performance": "performance",
    "leave": "leave",
    "router": "request",
}

_ACTION_LABELS = {
    "create_employment": "create an employment for",
    "update_employment": "update the employment for",
    "create_empl_position": "create",
    "create_empl_position_fulfillment": "fill a position for",
    "create_pay_grade": "create",
    "create_pay_history": "add a pay-history record for",
    "create_salary_step": "add a salary step to",
    "create_perf_review": "create a performance review for",
    "create_perf_review_item": "add an item to",
    "create_person_training": "assign training to",
    "update_training_status": "approve or reject",
    "create_empl_leave": "create a leave request for",
    "update_empl_leave": "update the leave request for",
    "approve_empl_leave": "approve the leave request for",
    "create_termination_reason": "create",
    "terminate_employment": "terminate the employment for",
    "read": "check",
    "update": "update",
    "close_payroll_period": "close the payroll period",
    "archive_hr_record": "archive the HR records for",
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
        "(employee / party, position, pay grade, performance review, training request "
        "or leave type)."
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
            f"I'll connect you with a human HR specialist to help you "
            f"{_ACTION_LABELS[action]} {request_phrase}."
        )
    if action:
        return f"I'll connect you with a human HR specialist to help you {_ACTION_LABELS[action]} this request."
    if domain:
        return f"I'll connect you with a human HR specialist to help with {request_phrase}."
    return "I'll connect you with a human HR specialist right away."


# ---------------------------------------------------------------------------
# Clause 8.1 / 8.2 - deterministic closure (orchestrator-owned tools)
# ---------------------------------------------------------------------------
_CLOSURE_ACTIONS = ("close_payroll_period", "archive_hr_record")


def _closure_gate(decision: RouteDecision, user_text: str) -> dict[str, Any] | None:
    """Return a response dict when the turn must stop before dispatch.

    ``None`` means the turn is not a closure, or the human has confirmed and
    the caller should execute the planned tool.
    """
    if decision.action not in _CLOSURE_ACTIONS:
        return None
    plan = closure_plan(decision.action, user_text)
    if plan.get("needs_period"):
        return {
            "status": "clarification_needed",
            "missing_fields": [_MISSING_FIELD_LABELS["has_period"]],
            "user_message": (
                "To close a payroll period I need the period - a month (e.g. "
                "2026-11) or a from/to date range."
            ),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_record"):
        return {
            "status": "clarification_needed",
            "missing_fields": [
                _MISSING_FIELD_LABELS["record_type"],
                _MISSING_FIELD_LABELS["has_party_id"],
            ],
            "user_message": (
                "To archive HR records I need the employee / party ID and which "
                "records to archive (pay history, leave or training)."
            ),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_confirmation"):
        args = plan["args"]
        target = (
            args.get("party_id")
            or f"{args.get('period_start')}..{args.get('period_end')}"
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
    """Run close_payroll_period / archive_hr_record at the orchestrator level."""
    plan = closure_plan(decision.action or "", user_text, approved=True)
    tool = plan.get("tool")
    args = plan.get("args") or {}
    if tool not in ("close_payroll_period", "archive_hr_record"):
        return {
            "status": "error",
            "route": decision.route,
            "violations": ["unknown closure tool"],
            "user_message": "I could not resolve the HR-closure action.",
        }
    fn = close_payroll_period if tool == "close_payroll_period" else archive_hr_record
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
            "user_message": "The HR-closure reply failed a guard-rail check.",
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

skill_middleware = HumanresSkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,   # one reference file per turn - see humanresskills.py
)

# Short router prompt - the actual decision was already made by Jev.
ORCHESTRATOR_PROMPT = """
You are an ERP Human Resources orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
   - route == "clarify"  -> ask the user for the listed missing_fields only.
   - route == "escalate" -> reply that a human will follow up; do not call tools.
   - route in {employment, performance, leave, router}
         -> call exactly ONE subagent via task(<route>, packet) where packet is:
              {"goal": <intent>, "entities": {...}, "skill_file": <path>,
               "approval_required": <bool>}
         -> the subagent returns compact JSON; pass it through.
   - a request to CLOSE a payroll period (8.1) or ARCHIVE HR records (8.2) never
         reaches you as a normal turn: the Python layer extracts the period /
         record set and runs close_payroll_period / archive_hr_record only after
         explicit human confirmation. If such a packet does reach you, call the
         closure tool yourself - never task a subagent.

Scope: employment relationships and positions, pay grades / salary steps / pay
history, performance reviews and their items, training assignment and approval,
leave requests and their approval, termination (type + reason), plus payroll
close / HR archive.

Never forward the full chat history. Only the packet.
Never invent party_id / empl_position_id / pay_grade_id / perf_review_id /
training_request_id / leave_type_id.
HR data is sensitive: never echo full PII back to the user or into your reply -
return opaque party / employment IDs and the non-identifying fields the tools
already redact.
Never create an employment, add pay history, create a performance review, assign
training, create or approve leave, or terminate an employment, without the
guard-rail evidence and human confirmation.
R-HR-000 - all writes set approval_required=true.
R-HR-001 - from_date must be earlier than thru_date.
R-HR-002 - a pay amount must be > 0 and carry a pay_grade reference.
R-HR-003 - do not request more leave hours than the remaining balance.
R-HR-004 - a performance-review item must use catalogued item-type and rating.
R-HR-005 - a termination needs a termination_type_id and a termination_reason_id.
R-HR-IMM - a terminated employment is read-only except via an approved reversal.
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
            employment_subagent(checkpointer=redis_cp, store=quatrant_store),
            performance_subagent(checkpointer=redis_cp, store=quatrant_store),
            leave_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "create_pay_history": True,       # salary write - irreversible
            "terminate_employment": True,     # terminal HR action
            "close_payroll_period": True,     # Clause 8.1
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
