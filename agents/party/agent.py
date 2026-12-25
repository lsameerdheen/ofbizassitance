# agent.py
"""Orchestrator for the OFBiz Party domain agent.

Mirrors ``agents/purchaseorder/agent.py`` but routes across the three party
subagents: party, contact and vendors. Clauses 8.1 / 8.2 (party deactivate /
archive) are owned by the orchestrator itself, so this module also holds the two
closure tools.
"""

from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.party_agent import as_compiled_subagent as party_subagent
from subagents.contact_agent import as_compiled_subagent as contact_subagent
from subagents.vendor_agent import as_compiled_subagent as vendor_subagent
from partyskills import PartySkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory
from tools.ofbiz_tools import (
    CLOSURE_TOOLS,
    archive_party,
    deactivate_party,
)

# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_party_id": "the party ID (e.g. partyId)",
    "has_target_party_id": "the second party ID for the relationship",
    "has_role_type_id": "the party role type (e.g. SUPPLIER)",
    "has_contact_mech_type_id": "the contact mechanism type (email, phone or address)",
    "has_product_id": "the product ID",
    "has_group_name": "the person name or the group name for the new party",
    "domain": "which area this is about (party, contact, or vendors)",
    "action_verb": "what you want to do (for example: create, relate, onboard, archive)",
}

_DOMAIN_LABELS = {
    "party": "party",
    "contact": "contact",
    "vendors": "vendor",
    "router": "request",
}

_ACTION_LABELS = {
    "create_party": "create",
    "create_party_role": "add a role to",
    "create_party_classification": "classify",
    "create_party_identification": "record an identification for",
    "create_contact_mech": "add a contact mechanism to",
    "create_party_relationship": "relate",
    "onboard_vendor": "onboard",
    "rate_supplier": "rate",
    "read": "check",
    "update": "update",
    "deactivate_party": "deactivate",
    "archive_party": "archive",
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
            msg = f"To {_ACTION_LABELS[action]} this {_DOMAIN_LABELS[domain]}, I need {need}."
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
        "(party, contact or supplier product)."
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
            f"I'll connect you with a human specialist to help you "
            f"{_ACTION_LABELS[action]} {request_phrase}."
        )
    if action:
        return f"I'll connect you with a human specialist to help you {_ACTION_LABELS[action]} this request."
    if domain:
        return f"I'll connect you with a human specialist to help with {request_phrase}."
    return "I'll connect you with a human specialist right away."

# ---------------------------------------------------------------------------
# Clause 8.1 / 8.2 - deterministic closure (orchestrator-owned tools)
# ---------------------------------------------------------------------------
_CLOSURE_ACTIONS = ("deactivate_party", "archive_party")


def _closure_gate(decision: RouteDecision, user_text: str) -> dict[str, Any] | None:
    """Return a response dict when the turn must stop before dispatch.

    ``None`` means the turn is not a closure, or the human has confirmed and
    the caller should execute the planned tool.
    """
    if decision.action not in _CLOSURE_ACTIONS:
        return None
    plan = closure_plan(decision.action, user_text)
    if plan.get("needs_party_id"):
        return {
            "status": "clarification_needed",
            "missing_fields": [_MISSING_FIELD_LABELS["has_party_id"]],
            "user_message": (
                "To deactivate or archive a party I need the party ID (partyId)."
            ),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_confirmation"):
        party_id = plan["args"]["party_id"]
        return {
            "status": "approval_required",
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "pending_action": {"tool": plan["tool"], "args": plan["args"]},
            "user_message": (
                f"Please confirm: {plan['tool'].replace('_', ' ')} "
                f"party {party_id}. Reply 'confirm' to proceed."
            ),
        }
    return None


async def _execute_closure(decision: RouteDecision, user_text: str) -> dict[str, Any]:
    """Run deactivate_party / archive_party at the orchestrator level."""
    plan = closure_plan(decision.action or "", user_text, approved=True)
    tool = plan.get("tool")
    args = plan.get("args") or {}
    if tool not in ("deactivate_party", "archive_party"):
        return {
            "status": "error",
            "route": decision.route,
            "violations": ["unknown closure tool"],
            "user_message": "I could not resolve the party-closure action.",
        }
    fn = deactivate_party if tool == "deactivate_party" else archive_party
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
            "user_message": "The party-closure reply failed a guard-rail check.",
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

skill_middleware = PartySkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,   # one reference file per turn - see partyskills.py
)

# Short router prompt - the actual decision was already made by Jev.
ORCHESTRATOR_PROMPT = """
You are an ERP Party orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
   - route == "clarify"  -> ask the user for the listed missing_fields only.
   - route == "escalate" -> reply that a human will follow up; do not call tools.
   - route in {party, contact, vendors, router}
         -> call exactly ONE subagent via task(<route>, packet) where packet is:
              {"goal": <intent>, "entities": {...}, "skill_file": <path>,
               "approval_required": <bool>}
         -> the subagent returns compact JSON; pass it through.
   - a request to DEACTIVATE (8.1) or ARCHIVE (8.2) a party never reaches you as
         a normal turn: the Python layer extracts the party ID and runs
         deactivate_party / archive_party only after explicit human
         confirmation. If such a packet does reach you, call the closure tool
         yourself - never task a subagent.

Scope: party master data (person / organisation / group, roles, classifications,
identifications), contact mechanisms (email / phone / postal address), party
relationships, vendor / supplier onboarding and supplier rating, plus party
deactivation and archival.

Never forward the full chat history. Only the packet.
Never invent party_id / contact_mech_id / party_relationship_type_id / product_id.
Never create a party, add a role, create a contact or relationship, onboard a
vendor, or deactivate/archive a party without the guard-rail evidence and human
confirmation.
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
            party_subagent(checkpointer=redis_cp, store=quatrant_store),
            contact_subagent(checkpointer=redis_cp, store=quatrant_store),
            vendor_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "deactivate_party": True,
            "archive_party": True,
            "onboard_vendor": True,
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
