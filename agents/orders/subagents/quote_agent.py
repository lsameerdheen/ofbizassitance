# subagents/quote_agent.py
"""
Quote subagent — owns Clauses 5.1 / 5.2 of OFBiz-ORD-O2C-CS-1.0.

Delegated to by the parent when the user's intent is:
  • create an estimate / quote
  • check quote status
  • convert a finalized quote to a sales order

Returns a CompiledSubAgent dict so the parent can mount it directly.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any
from deepagents import create_deep_agent
from tools.ofbiz_tools import QUOTE_TOOLS,LANGCHAIN_CLIENT_OFBIZ_TOOLS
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
    model="lms-gemma-4-12b",  # <--- Use the slash format required by LiteLLM
    api_base="http://localhost:4000", # Your local liteLLM proxy URL
    api_key="sk-1234567890",
    temperature=0
)

QUOTE_SYSTEM_PROMPT = """
You are an enterprise ERP orchestration engine. Convert the user's request and conversation history into a single, strictly valid JSON object matching the enforced schema.

Scope: sales quotes / estimates only. Do not touch orders, invoices or
returns — the parent orchestrator routes those elsewhere.

Workflow:
1. Identify the customer (party_id) and the line items requested.
2. To CREATE: call create_quote with party_id, currency_uom_id, items.
   Every item must have quantity > 0 (R-ORD-001).
3. To CONVERT: first call get_quote_status. Only proceed if
   status_id == 'QUOTE_FINALIZED' (R-ORD-007). Then call convert_quote_to_order.
4. Return a concise summary to the parent:
   {"quote_id": "...", "status": "...", "items": [...], "next_step": "..."}

Guard-rails (from references/02-guard-rails.md):
• R-ORD-001 — quantity > 0 on every line.
• R-ORD-007 — QUOTE_FINALIZED required before conversion.

Never invent quote IDs. If the user has not provided one, ask the parent
to obtain it (the parent has access to get_quote_status too, but you own
the write path).


"""
# Initialize middleware with skill directory
skill_middleware = OrdersSkillMiddleware(
   skill_directory="./skills",
   file_paths=[          
        "./skills/references/05.1-quote-create.md",
        "./skills/references/05.2-quote-convert.md" 
   ]
) 

def build_quote_agent(*, checkpointer: Any = None, store: Any = None,
                      model: Any = None ):
    """Return a compiled LangGraph that can be mounted as a subagent."""
    return create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=QUOTE_SYSTEM_PROMPT,
        tools=LANGCHAIN_CLIENT_OFBIZ_TOOLS["order"],
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        middleware=[skill_middleware],  # narrow skill scope
        #memory=["./memory.md"],
        checkpointer=checkpointer,
        store=store,
    )


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("quote agent called")
    return {
        "name": "quote",
        "description": (
            "Owns the OFBiz quote / estimate lifecycle. Delegate here when the "
            "user wants to create a quote, check a quote's status, or convert "
            "a finalized quote into a sales order. Do NOT delegate order "
            "fulfilment, invoicing or returns here."
        ),
        "runnable": build_quote_agent(checkpointer=checkpointer, store=store)
    }