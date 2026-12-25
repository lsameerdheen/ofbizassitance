# agent.py
"""Orchestrator for the OFBiz Other (misc / reference data) domain agent.

Mirrors ``agents/workeffort/agent.py`` but routes across the three
other-domain subagents: reference (UOM / enumeration / status / time periods),
documents (notes, documents, deliverables, service and entity-sync config) and
lookup (strictly read-only ``performFind``). Clause 8.1 (archive a reference
record) is owned by the orchestrator itself, so this module also holds the
closure tool.
"""

from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.reference_agent import as_compiled_subagent as reference_subagent
from subagents.documents_agent import as_compiled_subagent as documents_subagent
from subagents.lookup_agent import as_compiled_subagent as lookup_subagent
from otherskills import OtherSkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory
from tools.ofbiz_tools import (
    CLOSURE_TOOLS,
    archive_record,
)

# User-facing labels for internal clarify/missing-field keys.
_MISSING_FIELD_LABELS = {
    "has_reference_id": "the reference ID (uomId, enumId, statusId, tempExprId or customTimePeriodId)",
    "has_uom_id": "the unit-of-measure ID (uomId)",
    "has_enum_type_id": "the enumeration type ID (enumTypeId)",
    "has_status_id": "the status item ID (statusId)",
    "has_period_type_id": "the custom time period type (periodTypeId or its name)",
    "has_temp_expr_id": "the temporal expression ID (tempExprId)",
    "has_document_id": "the document ID (documentId)",
    "has_deliverable_id": "the deliverable ID (deliverableId)",
    "has_job_id": "the service / job configuration ID (jobId)",
    "has_entity_sync_id": "the entity-sync configuration ID (entitySyncId)",
    "has_entity_name": "the entity (table) name",
    "has_record_id": "the record's primary key",
    "is_write_operation": "whether this changes an ERP record",
    "domain": "which area this is about (reference, documents or lookup)",
    "action_verb": "what you want to do (for example: look up, create, add an attribute, search, archive)",
}

_DOMAIN_LABELS = {
    "reference": "reference-data",
    "documents": "document",
    "lookup": "lookup",
    "router": "request",
}

_ACTION_LABELS = {
    "create_uom": "create",
    "create_uom_conversion": "create a conversion for",
    "create_enumeration": "create",
    "create_status_item": "create",
    "create_custom_time_period": "create",
    "create_temporal_expression": "create",
    "create_note_data": "append",
    "create_document": "create",
    "update_document": "update",
    "create_document_attribute": "add an attribute to",
    "create_deliverable": "create",
    "create_service_config": "create",
    "create_entity_sync_config": "create",
    "perform_find": "search",
    "archive_record": "archive",
    "read": "look up",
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
        "(UOM, enumeration, status, time period, temporal expression, note or document) "
        "and, for a search, the entity name."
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
            f"I'll connect you with a human reference-data administrator to help you "
            f"{_ACTION_LABELS[action]} {request_phrase}."
        )
    if action:
        return (
            "I'll connect you with a human reference-data administrator to help you "
            f"{_ACTION_LABELS[action]} this request."
        )
    if domain:
        return (
            "I'll connect you with a human reference-data administrator to help with "
            f"{request_phrase}."
        )
    return "I'll connect you with a human reference-data administrator right away."


# ---------------------------------------------------------------------------
# Clause 8.1 - deterministic closure (orchestrator-owned tool)
# ---------------------------------------------------------------------------
_CLOSURE_ACTIONS = ("archive_record",)


def _closure_gate(decision: RouteDecision, user_text: str) -> dict[str, Any] | None:
    """Return a response dict when the turn must stop before dispatch.

    ``None`` means the turn is not a closure, or the human has confirmed and
    the caller should execute the planned tool.
    """
    if decision.action not in _CLOSURE_ACTIONS:
        return None
    plan = closure_plan(decision.action, user_text)
    if plan.get("needs_target"):
        missing = plan.get("missing") or []
        labels = [
            _MISSING_FIELD_LABELS["has_entity_name" if m == "entity_name"
                                 else "has_record_id"]
            for m in missing
        ]
        return {
            "status": "clarification_needed",
            "missing_fields": labels,
            "user_message": (
                "To archive a record I need "
                + " and ".join(labels)
                + "."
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
                f"Please confirm: archive {args.get('entity_name')} record "
                f"{args.get('record_id')}. Reply 'confirm' to proceed."
            ),
        }
    return None


async def _execute_closure(decision: RouteDecision, user_text: str) -> dict[str, Any]:
    """Run archive_record at the orchestrator level."""
    plan = closure_plan(decision.action or "", user_text, approved=True)
    tool = plan.get("tool")
    args = plan.get("args") or {}
    if tool != "archive_record":
        return {
            "status": "error",
            "route": decision.route,
            "violations": ["unknown closure tool"],
            "user_message": "I could not resolve the archive action.",
        }
    try:
        reply = await archive_record(**args)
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
            "user_message": "The archive reply failed a guard-rail check.",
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

skill_middleware = OtherSkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,   # one reference file per turn - see otherskills.py
)

# Short router prompt - the actual decision was already made by Jev.
ORCHESTRATOR_PROMPT = """
You are an ERP reference-data orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
   - route == "clarify"  -> ask the user for the listed missing_fields only.
   - route == "escalate" -> reply that a human will follow up; do not call tools.
   - route in {reference, documents, lookup, router}
         -> call exactly ONE subagent via task(<route>, packet) where packet is:
              {"goal": <intent>, "entities": {...}, "skill_file": <path>,
               "approval_required": <bool>}
         -> the subagent returns compact JSON; pass it through.
   - a request to ARCHIVE (8.1) a reference record never reaches you as a normal
         turn: the Python layer extracts the entity name and record ID and runs
         archive_record only after explicit human confirmation. If such a packet
         does reach you, call archive_record yourself - never task a subagent.

Scope: the OFBiz "everything else" bucket - units of measure and conversions,
geo, enumeration and status types, custom time periods, temporal expressions,
notes, documents and document attributes, deliverables, service / job
configuration, entity-sync configuration and read-only cross-domain performFind
lookups.

The lookup subagent is strictly read-only. Never route a write to it, and never
write to a table owned by another domain agent: a write that touches a specific
domain's table belongs to that domain's agent.
Never forward the full chat history. Only the packet.
Never invent uom_id / enum_id / status_id / custom_time_period_id / temp_expr_id /
note_id / document_id / deliverable_id / job_id / entity_sync_id / record_id.
Return opaque IDs and the non-sensitive columns the tools already return; never
copy note text, document text, descriptions or other free text into the memory
digest.
Never create, append, configure or archive without the guard-rail evidence and
human confirmation.
R-OTH-000 - all writes set approval_required=true.
R-OTH-001 - uom.uom_type_id must reference a valid uom_type.
R-OTH-002 - enumeration.enum_type_id must reference a valid enumeration_type.
R-OTH-003 - custom_time_period.from_date must be earlier than thru_date.
R-OTH-004 - a temporal_expression must resolve to at least one date.
R-OTH-005 - note_data is append-only; never update or delete a note.
R-OTH-IMM - a record in *_ARCHIVED is read-only except via a reversal.
The domain document states no business formulas - never invent a computation;
use the values the tools return.
"""


def build_orchestrator(*, redis_cp, quatrant_store):
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=ORCHESTRATOR_PROMPT,
        tools=CLOSURE_TOOLS,   # Clause 8.1 - orchestrator-owned
        middleware=[skill_middleware],
        # NOTE: memory is a digest string in state, not a file re-hydrated
        # into every subagent. See orchestrate() below.
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        subagents=[
            reference_subagent(checkpointer=redis_cp, store=quatrant_store),
            documents_subagent(checkpointer=redis_cp, store=quatrant_store),
            lookup_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "create_service_config": True,      # Clause 6.2 - scheduled work
            "create_entity_sync_config": True,  # Clause 6.2 - replication config
            "archive_record": True,             # Clause 8.1 - archival marker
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

    # Clause 8.1 - orchestrator-owned, deterministic, approval-gated.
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

    # Clause 8.1 - orchestrator-owned, deterministic, approval-gated.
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
