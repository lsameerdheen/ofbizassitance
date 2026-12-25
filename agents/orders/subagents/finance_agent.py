# subagents/finance_agent.py
"""
Finance subagent — owns Clauses 8.1 / 8.2 / 8.3 of OFBiz-ORD-O2C-CS-1.0.

Delegated to by the parent when the user's intent is:
  • invoice generation or discrepancy
  • return / RMA request
  • credit memo / refund
"""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any
from deepagents import create_deep_agent
from tools.ofbiz_tools import FINANCE_TOOLS,LANGCHAIN_CLIENT_OFBIZ_TOOLS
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
   file_patterns=["./skills/references/08*.md","./skills/references/09*.md"],
) 
# subagents/finance_agent.py  (only changed parts shown)

FINANCE_SYSTEM_PROMPT = """
Finance subagent. Scope: invoice, return (RMA), credit memo.
Input packet: {goal, entities, skill_file, approval_required}.
Load ONLY the skill_file given in the packet.

Rules:
  • R-ORD-004: return_quantity ≤ returnable quantity.
  • 8.3.5: total credited ≤ original invoice value for returned lines.
  • Never edit an invoice — issue a credit memo instead.
  • Never invent invoice_id / order_id.

Workflow (invoice): get_invoice_status → generate_invoice if shipped.
Workflow (return):  get_order_status → process_return → issue_credit_memo.
Workflow (discrepancy): get_invoice_status → issue_credit_memo.

Reply with compact JSON:
{"intent":"invoice|return|credit","invoice_id":"...","return_id":"...",
 "amount":123.45,"next_step":"..."}
"""

_FINANCE_TOOLS = {
    "invoice":   ["get_invoice_status", "generate_invoice"],
    "return":    ["get_order_status", "process_return", "issue_credit_memo"],
    "credit":    ["get_invoice_status", "issue_credit_memo"],
}

def build_finance_agent(*, checkpointer=None, store=None, intent: str = "invoice"):
    #from tools.ofbiz_tools import LANGCHAIN_CLIENT_OFBIZ_TOOLS
    #allowed = set(_FINANCE_TOOLS.get(intent, _FINANCE_TOOLS["invoice"]))
    #tools = [t for t in LANGCHAIN_CLIENT_OFBIZ_TOOLS["accounting"]
    #         if getattr(t, "name", "") in allowed]
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=FINANCE_SYSTEM_PROMPT,
        tools=LANGCHAIN_CLIENT_OFBIZ_TOOLS["accounting"],
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        middleware=[skill_middleware],
        # NO memory=[...] — memory_digest lives in state instead
        checkpointer=checkpointer,
        store=store,
    )

def as_compiled_subagent(*, checkpointer=None, store=None):
    return {
        "name": "finance",
        "description": (
            "Owns OFBiz invoicing, returns (RMA), and credit memos. "
            "Delegate here for invoice generation/discrepancy, RMA, or refunds."
        ),
        "runnable": build_finance_agent(checkpointer=checkpointer, store=store),
    }