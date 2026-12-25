# subagents/fulfilment_agent.py
"""
Fulfilment subagent — owns Clauses 7.1 → 7.5 of OFBiz-ORD-O2C-CS-1.0.

Delegated to by the parent when the user's intent is:
  • shipment delay / missing delivery / tracking inquiry
  • stock-out or allocation question
  • explicit pick / pack / ship request

Returns a CompiledSubAgent dict so the parent can mount it directly.
"""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any
from deepagents import create_deep_agent
from tools.ofbiz_tools import FULFILMENT_TOOLS,LANGCHAIN_CLIENT_OFBIZ_TOOLS
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM
from orderskills import OrdersSkillMiddleware



SUPER_MODEL =  ChatLiteLLM(
    custom_llm_provider="openai",
    model="lms-nvidia-nims",  # <--- Use the slash format required by LiteLLM
    api_base="http://localhost:4000/v1", # Your local liteLLM proxy URL
    api_key="sk-1234567890",
    temperature=0,
    timeout=3600
)

SIMPLE_MODEL= ChatLiteLLM (
    model="lms-gemma-4-12b",   # <--- Use the slash format required by LiteLLM
    api_base="http://localhost:4000", # Your local liteLLM proxy URL
    api_key="sk-1234567890",
    temperature=0
)

# Initialize middleware with skill directory
skill_middleware = OrdersSkillMiddleware(
   skill_directory="./skills",
   file_patterns=["07*.md"],
) 


FULFILMENT_SYSTEM_PROMPT = """

ou are an enterprise ERP orchestration engine. Convert the user's request and conversation history into a single, strictly valid JSON object matching the enforced schema.
Scope: inventory allocation, picking, packing and shipping. Do not touch
quotes, invoices or returns — the parent orchestrator routes those.

Workflow — DELAY / MISSING DELIVERY inquiry:
1. Call get_order_status(order_id) → capture status_id, items, ship groups.
2. Call get_shipment_status(order_id) → look for ItemIssuance + tracking.
3. Diagnose by evidence:
   a. status_id == 'ORDER_CREATED'         → not approved; recommend approval
   b. status_id == 'ORDER_HOLD'            → hold; escalate to parent (finance/sales ops)
   c. status_id in (APPROVED, PROCESSING)  → still pre-ship
        - no reservations       → call allocate_inventory (if stock exists)
        - no picklist           → call create_picklist
        - picklist not picked   → call confirm_picking
        - no shipment           → call create_packslip then ship_order
   d. status_id == 'ORDER_COMPLETED'       → shipped; carrier delay
        - return tracking + carrier to parent for customer reply
4. NEVER ship an order without evidence that picking was confirmed
   (Skill 7.3 must precede 7.5).

Workflow — EXPLICIT ship request:
1. Re-verify get_order_status == ORDER_PROCESSING.
2. Re-verify reservations exist via get_shipment_status.
3. Call ship_order(order_id, shipment_id, carrier).

Guard-rails (references/02-guard-rails.md):
• R-ORD-002 — ship group must exist before allocation.
• R-ORD-003 — header cannot move to ORDER_COMPLETED until all items
  are ITEM_COMPLETED or ITEM_CANCELLED.
• Reserved quantity ≤ on-hand (Skill 7.1.5).

Reply to the parent in compact JSON:
{"order_id": "...", "status": "...", "root_cause": "...",
 "actions_taken": [...], "shipment": {"carrier": "...", "tracking": "..."},
 "customer_reply": "..."}


"""

def build_fulfilment_agent(*, checkpointer: Any = None, store: Any = None,
                           model: Any = None ):
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=FULFILMENT_SYSTEM_PROMPT,
        tools=LANGCHAIN_CLIENT_OFBIZ_TOOLS["inventory"] + LANGCHAIN_CLIENT_OFBIZ_TOOLS["shipment"],
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        middleware=[skill_middleware],
        #memory=["./memory.md"],
        checkpointer=checkpointer,
        store=store,
    )


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    print("fulfilment agent called")
    return {
        "name": "fulfilment",
        "description": (
            "Owns OFBiz inventory allocation, picklist creation, picking "
            "confirmation, packing, and shipping. Delegate here when the user "
            "reports shipment delay, missing delivery, stock-out, or asks to "
            "pick/pack/ship an order. Not for quotes, invoices, or returns."
        ),
        "runnable": build_fulfilment_agent(checkpointer=checkpointer, store=store)
    }