# agent.py
"""Orchestrator for the OFBiz Accounting domain agent.

Mirrors the purchaseorder blueprint but routes across the five accounting
subagents: invoicing, payments, ledger, budgeting and assets.
"""
from __future__ import annotations

import asyncio
from dataclasses import asdict
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from subagents.invoicing_agent import as_compiled_subagent as invoicing_subagent
from subagents.payments_agent import as_compiled_subagent as payments_subagent
from subagents.ledger_agent import as_compiled_subagent as ledger_subagent
from subagents.budgeting_agent import as_compiled_subagent as budgeting_subagent
from subagents.assets_agent import as_compiled_subagent as assets_subagent
from accountingskills import AccountingSkillMiddleware
from systemonedecition import decide, verify, RouteDecision, closure_plan
from memorycompress import compress_memory


_MISSING_FIELD_LABELS = {
    "has_invoice_id": "the invoice ID (e.g. invoiceId)",
    "has_payment_id": "the payment ID (e.g. paymentId)",
    "has_gl_account": "the GL account ID/code",
    "has_budget_id": "the budget ID",
    "has_fixed_asset_id": "the fixed asset ID",
    "has_party_id": "the party/customer/vendor ID",
    "has_period_id": "the accounting time period ID (e.g. customTimePeriodId)",
    "domain": "which area this is about (invoicing, payments, ledger, budgeting, or assets)",
    "action_verb": "what you want to do (for example: create, check, apply, settle, void, post, close, archive)",
}

_DOMAIN_LABELS = {
    "invoicing": "invoice",
    "payments": "payment",
    "ledger": "general ledger/period",
    "budgeting": "budget",
    "assets": "fixed asset",
    "router": "request",
}

_ACTION_LABELS = {
    "create": "create", "read": "check", "update": "update", "apply": "apply",
    "settle": "settle", "void": "void", "post": "post", "close": "close",
    "archive": "archive", "escalate": "escalate", "explain": "explain",
}


def _clarify_user_message(decision: RouteDecision) -> tuple[str, list[str]]:
    domain = decision.domain if decision.domain in _DOMAIN_LABELS else None
    action = decision.action if decision.action in _ACTION_LABELS else None
    missing = [f for f in decision.missing_fields
               if not ((f == "domain" and domain) or (f == "action_verb" and action))]
    labels = [_MISSING_FIELD_LABELS[f] for f in missing if f in _MISSING_FIELD_LABELS]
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
        return (f"I understand you want to {_ACTION_LABELS[action]} a {_DOMAIN_LABELS[domain]} request, "
                "but I need a bit more detail to proceed. Please clarify what you need."), []
    if domain:
        return (f"I understand this is a {_DOMAIN_LABELS[domain]} request, but I need a bit more detail. "
                "Please clarify what you want to do and include any relevant ID."), []
    return ("Could you clarify what you need help with? Please include the relevant ID "
            "(invoice, payment, GL account, budget, fixed asset, or period)."), []


def _escalate_user_message(decision: RouteDecision) -> str:
    domain = decision.domain if decision.domain in _DOMAIN_LABELS else None
    action = decision.action if decision.action in _ACTION_LABELS and decision.action != "escalate" else None
    request_phrase = "this request" if domain in (None, "router") else f"this {_DOMAIN_LABELS[domain]} request"
    if domain and action:
        return f"I'll connect you with a human specialist to help you {_ACTION_LABELS[action]} {request_phrase}."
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

skill_middleware = AccountingSkillMiddleware(
    skill_directory="./skills",
    file_paths=["./skills/SKILL.md"],
    max_files=1,
)

ORCHESTRATOR_PROMPT = """
You are an ERP Accounting orchestrator. Route, do not execute.

You receive a precomputed RouteDecision. Follow it exactly:
  - route == "clarify"  -> ask the user for the listed missing_fields only.
  - route == "escalate" -> reply that a human will follow up; do not call tools.
  - route in {invoicing, payments, ledger, budgeting, assets, router}
        -> call exactly ONE subagent via task(<route>, packet) where packet is:
             {"goal": <intent>, "entities": {...}, "skill_file": <path>,
              "approval_required": <bool>}
        -> the subagent returns compact JSON; pass it through.

Scope: invoices, payments, general ledger/periods, budgets, fixed assets.
Never forward the full chat history. Only the packet.
Never invent invoice/payment/gl/budget/asset/period IDs.
Never apply/settle/void/post/close/archive without explicit confirmation/approval.
"""


def build_orchestrator(*, redis_cp, quatrant_store):
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=ORCHESTRATOR_PROMPT,
        middleware=[skill_middleware],
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        subagents=[
            invoicing_subagent(checkpointer=redis_cp, store=quatrant_store),
            payments_subagent(checkpointer=redis_cp, store=quatrant_store),
            ledger_subagent(checkpointer=redis_cp, store=quatrant_store),
            budgeting_subagent(checkpointer=redis_cp, store=quatrant_store),
            assets_subagent(checkpointer=redis_cp, store=quatrant_store),
        ],
        checkpointer=redis_cp,
        store=quatrant_store,
        interrupt_on={
            "apply_payment": True,
            "settle_payment": True,
            "void_invoice": True,
            "post_gl_transaction": True,
            "close_period": True,
            "archive_period": True,
        },
    )


def _closure_gate(decision: RouteDecision, user_text: str) -> dict[str, Any] | None:
    """Handle period close/archive as an orchestrator-owned confirmation gate."""
    if not (decision.domain == "ledger" and decision.action in {"close", "archive"}):
        return None
    plan = closure_plan(decision.action, user_text)
    if not plan.get("period_id"):
        return {
            "status": "clarification_needed",
            "missing_fields": ["has_period_id"],
            "user_message": "To close/archive this accounting period, I need the accounting time period ID (e.g. customTimePeriodId).",
            "route": "clarify",
            "domain": decision.domain,
            "action": decision.action,
        }
    if plan.get("needs_confirmation"):
        verb = "close" if decision.action == "close" else "archive"
        return {
            "status": "confirmation_required",
            "approval_required": True,
            "route": decision.route,
            "domain": decision.domain,
            "action": decision.action,
            "skill_file": decision.skill_file,
            "plan": plan,
            "user_message": (
                f"I can {verb} period {plan['period_id']} (tool: {plan['tool']}). "
                "Please reply with explicit confirmation (e.g. 'confirm') to proceed."
            ),
        }
    return None


def _extract_reply(result: dict[str, Any]) -> dict[str, Any]:
    msgs = result.get("messages", [])
    for m in reversed(msgs):
        content = getattr(m, "content", None) or (m.get("content") if isinstance(m, dict) else None)
        if isinstance(content, str) and content.lstrip().startswith("{"):
            import json
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                continue
    return {"intent": "unknown", "status": "success", "raw": str(msgs[-1].content)[:500] if msgs else ""}


async def orchestrate_async(
    user_text: str,
    *,
    memory_digest: str = "",
    agent: Any,
    thread_id: str,
    ofbiz_token: str = "",
) -> dict:
    decision: RouteDecision = await asyncio.to_thread(decide, user_text, memory_digest)
    decision_dict = asdict(decision)
    new_digest, memory_md = await compress_memory(
        memory_digest, user_text, decision_dict, reply=None, thread_id=thread_id,
    )

    if decision.route == "clarify":
        user_message, missing = _clarify_user_message(decision)
        return {"status": "clarification_needed", "missing_fields": missing, "user_message": user_message,
                "route": decision.route, "domain": decision.domain, "action": decision.action,
                "memory_digest": new_digest, "memory_md": memory_md}

    if decision.route == "escalate":
        return {"status": "escalated", "user_message": _escalate_user_message(decision),
                "route": decision.route, "domain": decision.domain, "action": decision.action,
                "memory_digest": new_digest, "memory_md": memory_md}

    gate = _closure_gate(decision, user_text)
    if gate:
        gate["memory_digest"] = new_digest
        gate["memory_md"] = memory_md
        return gate

    packet = {"goal": user_text, "entities": {}, "skill_file": decision.skill_file,
              "approval_required": decision.approval_required}
    cfg = {"configurable": {"thread_id": thread_id}, "ofbiz_token": ofbiz_token}
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": str(packet)}], "route": decision.route,
         "level": decision.level, "priority": decision.priority, "memory_digest": memory_digest,
         "memory_md": memory_md},
        config=cfg,
        context={"user_id": thread_id},
    )

    reply = _extract_reply(result)
    ok, violations = verify(reply)
    if not ok:
        return {"status": "error", "route": decision.route, "violations": violations,
                "user_message": "The specialist reply failed a guard-rail check.",
                "raw_reply": reply, "memory_digest": new_digest, "memory_md": memory_md}
    return {"status": "success", "route": decision.route, "reply": reply, "memory_digest": new_digest}
