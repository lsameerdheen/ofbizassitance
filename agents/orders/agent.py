# agent.py
from __future__ import annotations

from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langgraph.checkpoint.redis.aio import AsyncRedisSaver
from langgraph.store.qdrant import AsyncQdrantStore
from langchain_litellm import ChatLiteLLM

from tools.ofbiz_tools import (
    get_order_status, get_quote_status, get_invoice_status,
    generate_invoice, process_return, ship_order,
)
from subagents.quote_agent import as_compiled_subagent as quote_subagent
from subagents.fulfilment_agent import as_compiled_subagent as fulfilment_subagent
from subagents.finance_agent import as_compiled_subagent as finance_subagent
from orderskills import OrdersSkillMiddleware
from systemonedecition import decide, verify, RouteDecision
import asyncio
from systemonedecition import decide, verify, RouteDecision   # decide_async version below
from memorycompress import compress_memory
from dataclasses import asdict, dataclass


# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_order_id": "the sales order ID (e.g. orderId)",
    "has_quote_id": "the quote ID (e.g. quoteId)",
    "has_invoice_id": "the invoice ID (e.g. invoiceId)",
    "has_return_id": "the return/RMA ID (e.g. returnId)",
    "has_line_item": "the line item (order item/sequence, SKU, or productId)",
    "domain": "which area this is about (quote, fulfilment, or finance)",
    "action_verb": "what you want to do (for example: check status, create, update, cancel)",
}

_DOMAIN_LABELS = {
    "quote": "quote",
    "fulfilment": "fulfilment/order",
    "finance": "invoice/finance",
    "router": "request",
}

_ACTION_LABELS = {
    "create": "create",
    "read": "check",
    "update": "update",
    "convert": "convert",
    "cancel": "cancel",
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
        # Unknown/internal keys are intentionally not echoed to the user.

    if labels:
        need = ", ".join(labels)
        if domain and action:
            msg = f"To { _ACTION_LABELS[action] } this {_DOMAIN_LABELS[domain]}, I need {need}."
        elif domain:
            msg = f"For this {_DOMAIN_LABELS[domain]} request, I need {need}."
        else:
            msg = f"I need {need}."
        return msg, labels

    # No actionable missing field (e.g. ambiguous request but domain/action known).
    if domain and action:
        return (
            f"I understand you want to {_ACTION_LABELS[action]} a {_DOMAIN_LABELS[domain]} request, "
            "but I need a bit more detail to proceed. Please clarify what you need."
        ), []
    if domain:
        return (
            f"I understand this is a {_DOMAIN_LABELS[domain]} request, but I need a bit more detail. "
            "Please clarify what you want to do and include any relevant ID."
        ), []
    return "Could you clarify what you need help with? Please include the relevant ID (order, quote, invoice, or return).", []


def _escalate_user_message(decision: RouteDecision) -> str:
    """Build a user-facing escalation message with identified domain/action context.

    Mirrors ``_clarify_user_message``: references the request the user actually
    made, never internal routing keys. The ``escalate`` action is the handoff
    itself, so it is not repeated back as if it were the user's task (e.g.
    "escalate this quote").
    """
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

skill_middleware = OrdersSkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,   # one reference file per turn — see orderskills.py
)


# Short router prompt — the actual decision was already made by Jev.
ORCHESTRATOR_PROMPT = """
You are an ERP O2C orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
  • route == "clarify"  → ask the user for the listed missing_fields only.
  • route == "escalate" → reply that a human will follow up; do not call tools.
  • route in {quote, fulfilment, finance, router}
        → call exactly ONE subagent via task(<route>, packet) where packet is:
             {"goal": <intent>, "entities": {...}, "skill_file": <path>,
              "approval_required": <bool>}
        → the subagent returns compact JSON; pass it through.

Never forward the full chat history. Only the packet.
Never invent order_id / quote_id / invoice_id.
"""


def build_orchestrator(*, redis_cp, quatrant_store):
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=ORCHESTRATOR_PROMPT,
        middleware=[skill_middleware],
        # NOTE: memory is now a digest string in state, not a file re-hydrated
        # into every subagent. See orchestrate() below.
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        subagents=[
            quote_subagent(checkpointer=redis_cp, store=quatrant_store),
            fulfilment_subagent(checkpointer=redis_cp, store=quatrant_store),
            finance_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "generate_invoice":  False,
            "ship_order":        True,
            "issue_credit_memo": True,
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
    1. Ask Jev one System One request → RouteDecision.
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

    packet = {
        "goal": user_text,
        "entities": {},  # filled from entity extraction if you enable it later
        "skill_file": decision.skill_file,
        "approval_required": decision.approval_required,
    }
    print("orchestrate: packet,thread_id = ",packet,thread_id )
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
    return {"status": "success", "route": decision.route, "reply": reply}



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
    # compress_memory is a coroutine function — await it directly. Passing it to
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
            "memory_md": memory_md,        # optional — for tracing / UI display
        }

    if decision.route == "escalate":
        return {
            "status": "escalated",
            "user_message": _escalate_user_message(decision),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "memory_digest": new_digest,
            "memory_md": memory_md,        # optional — for tracing / UI display
        }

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
            "memory_md": memory_md,        # optional — for tracing / UI display,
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
            "memory_md": memory_md,        # optional — for tracing / UI display
        }

    return {"status": "success", "route": decision.route, "reply": reply, "memory_digest": new_digest}