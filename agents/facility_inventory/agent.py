# agent.py
from __future__ import annotations

from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM
from facilityinventoryskills import FacilityInventorySkillMiddleware
from systemonedecition import decide, verify, RouteDecision
import asyncio
from memorycompress import compress_memory
from dataclasses import asdict, dataclass

# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_facility_id": "the facility ID (e.g. FAC-1001)",
    "has_inventory_item_id": "the inventory item ID (e.g. ITEM-2001)",
    "has_quantity": "the quantity involved",
    "has_facility_contact": "the facility contact mechanism ID",
    "domain": "which area this is about (facility, stock, stocktake)",
    "action_verb": "what you want to do (create, read, update, cancel, etc.)",
}

_DOMAIN_LABELS = {
    "facility": "facility",
    "stock": "stock",
    "stocktake": "stocktake",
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
    """Build a user-facing clarification prompt from a RouteDecision."""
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
            msg = f"To { _ACTION_LABELS[action] } this {_DOMAIN_LABELS[domain]}, I need {need}."
        elif domain:
            msg = f"For this {_DOMAIN_LABELS[domain]} request, I need {need}."
        else:
            msg = f"I need {need}."
        return msg, labels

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
    return "Could you clarify what you need help with? Please include the relevant ID (facility, stock, or stocktake).", []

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
    model="lms-gemma-4-12b",
    api_base="http://localhost:4000",
    api_key="sk-1234567890",
    temperature=0,
)

skill_middleware = FacilityInventorySkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,
)

ORCHESTRATOR_PROMPT = """You are an ERP facility & inventory orchestrator. Route, do not execute.
You receive a precomputed RouteDecision. Follow it exactly:
   • route == "clarify"  → ask the user for the listed missing_fields only.
   • route == "escalate" → reply that a human will follow up; do not call tools.
   • route in {facility, stock, stocktake}
        → call exactly ONE subagent via task(<route>, packet) where packet is:
              {"goal": <intent>, "entities": {...}, "skill_file": <path>,
               "approval_required": <bool>} 
   → the subagent returns compact JSON; pass it through.
Never forward the full chat history. Only the packet.
Never invent facility_id / inventory_item_id. 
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
            # subagents are compiled elsewhere and passed in via the packet's skill_file
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "create_inventory_transfer": False,
            "create_physical_inventory": True,
            "create_inventory_item_variance": True,
            "archive_facility": True,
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
    """1. Ask Jev one System One request → RouteDecision.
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
        "entities": {},
        "skill_file": decision.skill_file,
        "approval_required": decision.approval_required,
    }
    print("orchestrate: packet,thread_id = ",packet,thread_id)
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
    """Async wrapper used by the agent pool."""
    decision: RouteDecision = await asyncio.to_thread(
        decide, user_text, memory_digest
    )
    decision_dict = asdict(decision)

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
            "memory_md": memory_md,
        }

    if decision.route == "escalate":
        return {
            "status": "escalated",
            "user_message": _escalate_user_message(decision),
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "memory_digest": new_digest,
            "memory_md": memory_md,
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
            "memory_md": memory_md,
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
            "memory_md": memory_md,
        }

    return {"status": "success", "route": decision.route, "reply": reply, "memory_digest": new_digest}