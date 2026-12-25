# agent.py
"""Orchestrator for the OFBiz Marketing domain agent.

Mirrors ``agents/product/agent.py`` but routes across the three marketing
subagents: campaigns, segments and opportunities. Clauses 8.1 / 8.2 (campaign
close / archive) are owned by the orchestrator itself, so this module also holds
the two closure tools.
"""

from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.campaigns_agent import as_compiled_subagent as campaigns_subagent
from subagents.segments_agent import as_compiled_subagent as segments_subagent
from subagents.opportunities_agent import as_compiled_subagent as opportunities_subagent
from marketingskills import MarketingSkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory
from tools.ofbiz_tools import (
    CLOSURE_TOOLS,
    archive_campaign,
    close_campaign,
)

# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_campaign_id": "the campaign ID (e.g. campaignId)",
    "has_party_id": "the party ID",
    "has_contact_list_id": "the contact list ID",
    "has_segment_group_id": "the segment group ID",
    "has_subscription_id": "the subscription ID",
    "has_sales_opportunity_id": "the sales opportunity ID",
    "has_opportunity_stage_id": "the sales opportunity stage ID",
    "has_tracking_code_id": "the tracking code ID",
    "has_order_id": "the order ID attributed to the tracking code",
    "domain": "which area this is about (campaigns, segments, or opportunities)",
    "action_verb": "what you want to do (for example: create, update, close, archive)",
}

_DOMAIN_LABELS = {
    "campaigns": "campaign",
    "segments": "segment",
    "opportunities": "opportunity",
    "router": "request",
}

_ACTION_LABELS = {
    "create_campaign": "create",
    "update_campaign": "update",
    "add_campaign_role": "add a role to",
    "add_campaign_price": "add a price rule to",
    "add_campaign_promo": "add a promotion to",
    "create_contact_list": "create",
    "add_contact_list_party": "add a party to",
    "sign_up_contact_list": "opt a party into",
    "create_segment_group": "create",
    "add_segment_group_classification": "add a classification to",
    "create_subscription": "create a subscription for",
    "create_subscription_activity": "record an activity for",
    "record_subscription_comm_event": "record consent for",
    "create_sales_opportunity": "create",
    "update_sales_opportunity_stage": "move to a new stage",
    "create_sales_opportunity_stage": "create",
    "create_tracking_code": "create",
    "create_tracking_code_order": "attribute an order to",
    "record_tracking_code_visit": "record a visit for",
    "read": "check",
    "update": "update",
    "close_campaign": "close",
    "archive_campaign": "archive",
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
        "(campaign, contact list, segment, subscription, opportunity or tracking code)."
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
_CLOSURE_ACTIONS = ("close_campaign", "archive_campaign")


def _closure_gate(decision: RouteDecision, user_text: str) -> dict[str, Any] | None:
    """Return a response dict when the turn must stop before dispatch.

    ``None`` means the turn is not a closure, or the human has confirmed and
    the caller should execute the planned tool.
    """
    if decision.action not in _CLOSURE_ACTIONS:
        return None
    plan = closure_plan(decision.action, user_text)
    if plan.get("needs_campaign_id"):
        return {
            "status": "clarification_needed",
            "missing_fields": [_MISSING_FIELD_LABELS["has_campaign_id"]],
            "user_message": (
                "To close or archive a campaign I need the campaign ID "
                "(campaignId)."
            ),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_confirmation"):
        campaign_id = plan["args"]["campaign_id"]
        return {
            "status": "approval_required",
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "pending_action": {"tool": plan["tool"], "args": plan["args"]},
            "user_message": (
                f"Please confirm: {plan['tool'].replace('_', ' ')} "
                f"campaign {campaign_id}. Reply 'confirm' to proceed."
            ),
        }
    return None


async def _execute_closure(decision: RouteDecision, user_text: str) -> dict[str, Any]:
    """Run close_campaign / archive_campaign at the orchestrator level."""
    plan = closure_plan(decision.action or "", user_text, approved=True)
    tool = plan.get("tool")
    args = plan.get("args") or {}
    if tool not in ("close_campaign", "archive_campaign"):
        return {
            "status": "error",
            "route": decision.route,
            "violations": ["unknown closure tool"],
            "user_message": "I could not resolve the campaign-closure action.",
        }
    fn = close_campaign if tool == "close_campaign" else archive_campaign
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
            "user_message": "The campaign-closure reply failed a guard-rail check.",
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

skill_middleware = MarketingSkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,   # one reference file per turn - see marketingskills.py
)

# Short router prompt - the actual decision was already made by Jev.
ORCHESTRATOR_PROMPT = """
You are an ERP Marketing orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
   - route == "clarify"  -> ask the user for the listed missing_fields only.
   - route == "escalate" -> reply that a human will follow up; do not call tools.
   - route in {campaigns, segments, opportunities, router}
         -> call exactly ONE subagent via task(<route>, packet) where packet is:
              {"goal": <intent>, "entities": {...}, "skill_file": <path>,
               "approval_required": <bool>}
         -> the subagent returns compact JSON; pass it through.
   - a request to CLOSE (8.1) or ARCHIVE (8.2) a campaign never reaches you as a
         normal turn: the Python layer extracts the campaign ID and runs
         close_campaign / archive_campaign only after explicit human
         confirmation. If such a packet does reach you, call the closure tool
         yourself - never task a subagent.

Scope: marketing campaigns (marketing_campaign and campaign roles / prices /
promos), contact lists and segment groups, subscriptions and their consent
evidence, sales opportunities (stage / history) and tracking codes (orders /
visits), plus campaign close / archive.

Never forward the full chat history. Only the packet.
Never invent campaign_id / contact_list_id / segment_group_id / party_id /
subscription_id / sales_opportunity_id / opportunity_stage_id / tracking_code_id /
order_id.
Never create a campaign, contact list, segment group, sales opportunity or
tracking code, add a party to a contact list, or close/archive a campaign,
without the guard-rail evidence and human confirmation.
R-MKTG-005 - any write touching subscription or contact_list_party must record
consent (a subscription_comm_event or an opt-in contact_list_party_status);
never trust the model to assert consent.
R-MKTG-IMM - a campaign in MKTG_COMPLETED / MKTG_CANCELLED is read-only except
the closure path.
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
            campaigns_subagent(checkpointer=redis_cp, store=quatrant_store),
            segments_subagent(checkpointer=redis_cp, store=quatrant_store),
            opportunities_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "create_campaign": True,
            "add_contact_list_party": True,   # bulk contact_list add
            "close_campaign": True,
            "archive_campaign": True,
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
