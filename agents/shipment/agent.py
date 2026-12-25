# agent.py
"""Orchestrator for the OFBiz Shipment domain agent."""
from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.outbound_agent import as_compiled_subagent as outbound_subagent
from subagents.packing_agent import as_compiled_subagent as packing_subagent
from subagents.delivery_agent import as_compiled_subagent as delivery_subagent
from shipmentskills import ShipmentSkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory

_MISSING_FIELD_LABELS = {
    "has_shipment_id": "the shipment ID (e.g. SHP-1001)",
    "has_order_id": "the sales/order ID",
    "has_picklist_id": "the picklist ID",
    "has_package_id": "the package ID",
    "domain": "which shipment area this is about (outbound/picking, packing/carrier, delivery/receipt)",
    "action_verb": "what you want to do (create/pick/pack/ship/deliver/close/archive/etc.)",
}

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


def build_orchestrator(model=None, *, checkpointer: Any = None, store: Any = None):
    """Build the top-level Shipment orchestrator."""
    agent_model = model or SIMPLE_MODEL
    return create_deep_agent(
        model=agent_model,
        checkpointer=checkpointer,
        store=store,
        skills=["./skills/"],
        memory=["./AGENTS.md"],
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        subagents=[
            outbound_subagent(checkpointer=checkpointer, store=store),
            packing_subagent(checkpointer=checkpointer, store=store),
            delivery_subagent(checkpointer=checkpointer, store=store),
        ],
        middleware=[
            ShipmentSkillMiddleware(skill_directory="./skills"),
        ],
        system_prompt=(
            "You are the OFBiz Shipment orchestrator. "
            "Use the decision route to pick the right subagent. "
            "Never guess shipment/order/package IDs. "
            "For write/physical operations, require confirmation/approval as indicated. "
            "Do not perform financial settlement; shipment domain only handles logistics."
        ),
    )


def _clarify_text(decision: RouteDecision) -> str:
    if decision.missing_fields:
        labels = [_MISSING_FIELD_LABELS.get(f, f.replace('_', ' ')) for f in decision.missing_fields]
        if len(labels) == 1:
            return f"I can help with that. Please provide {labels[0]}."
        return "I can help with that. Please provide: " + ", ".join(labels) + "."
    return "I need a bit more detail to route this shipment request safely. Please include the shipment/order ID and the action you want."


def _escalate_text(decision: RouteDecision) -> str:
    return "This request requires human review or is a policy exception. I can't proceed automatically."


async def orchestrate_async(user_text: str, *, thread_id: str, memory_digest: str = "", agent=None, context: dict[str, Any] | None = None) -> dict[str, Any]:
    decision = decide(user_text, memory_digest)
    reply: dict[str, Any] = {
        "route": decision.route,
        "domain": decision.domain,
        "action": decision.action,
        "skill_file": decision.skill_file,
        "approval_required": decision.approval_required,
        "decision": asdict(decision),
    }

    if decision.route == "clarify":
        reply["status"] = "clarification_needed"
        reply["text"] = _clarify_text(decision)
    elif decision.route == "escalate":
        reply["status"] = "escalated"
        reply["text"] = _escalate_text(decision)
    else:
        # Closure fast-path: tests/ops expect deterministic handling.
        if decision.action in {"close", "archive"}:
            plan = closure_plan(decision.action, user_text)
            if plan.get("needs_shipment_id"):
                reply["status"] = "clarification_needed"
                reply["text"] = _clarify_text(RouteDecision(missing_fields=["has_shipment_id"]))
            elif plan.get("needs_confirmation") and not (context or {}).get("confirm"):
                reply["status"] = "approval_required"
                reply["text"] = f"Approval required before {decision.action} shipment {plan['args']['shipment_id']}. Reply with 'confirm' to proceed."
                reply["plan"] = plan
            else:
                # Execute via tools directly (safe deterministic path)
                from tools.ofbiz_tools import close_shipment, archive_shipment
                try:
                    if decision.action == "close":
                        result = await close_shipment.ainvoke(plan["args"])
                    else:
                        result = await archive_shipment.ainvoke(plan["args"])
                    reply["status"] = "success"
                    reply["text"] = f"Shipment {plan['args']['shipment_id']} {decision.action}d."
                    reply["result"] = result
                except Exception as exc:
                    reply["status"] = "error"
                    reply["text"] = f"Failed to {decision.action} shipment: {exc}"
        else:
            # Delegate to subagent via deep agent
            if agent is None:
                agent = build_orchestrator()
            prompt = (
                f"Route: {decision.route}\nAction: {decision.action}\nSkill: {decision.skill_file}\n"
                f"Approval required: {decision.approval_required}\n"
                f"Memory digest:\n{memory_digest}\n\nUser request:\n{user_text}\n"
            )
            result = await agent.ainvoke(
                {"messages": [{"role": "user", "content": prompt}]},
                config={"configurable": {"thread_id": thread_id}},
            )
            # Extract last message text
            text = ""
            try:
                msgs = result.get("messages", []) if isinstance(result, dict) else []
                if msgs:
                    last = msgs[-1]
                    content = getattr(last, "content", None) or (last.get("content") if isinstance(last, dict) else "")
                    if isinstance(content, list):
                        text = "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)
                    else:
                        text = str(content or "")
            except Exception:
                text = str(result)
            reply["status"] = "success"
            reply["text"] = text or "Done."
            reply["raw_result"] = str(type(result))

    # Verification (best-effort, attach only)
    try:
        ok, violations = verify({"intent": decision.action or decision.domain or "shipment", "status": reply.get("status"), "message": reply.get("text")})
        reply["verify"] = {"ok": ok, "violations": violations}
    except Exception:
        pass

    # Memory compression (authoritative state handled by caller; this returns digest)
    try:
        new_digest = await compress_memory(
            previous_digest=memory_digest,
            user_text=user_text,
            assistant_text=reply.get("text", ""),
            route=decision.route,
            status=reply.get("status", ""),
            thread_id=thread_id,
        )
        reply["memory_digest"] = new_digest
    except Exception:
        reply["memory_digest"] = memory_digest

    return reply


def orchestrate(user_text: str, **kwargs):
    return asyncio.run(orchestrate_async(user_text, **kwargs))
