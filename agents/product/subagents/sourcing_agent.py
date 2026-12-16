# subagents/sourcing_agent.py
"""Sourcing subagent - owns Clauses 7.1 / 7.2 of the product spec.

Delegated to by the parent when the user's intent is:
  - map a supplier / vendor to a product
  - record a product average cost
  - map a product to a GL account (rejected with a pointer to accounting)
  - inspect a product's sourcing
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import SOURCING_TOOLS
from subagents._common import SOURCING_SYSTEM_PROMPT
from subagents._factory import build_product_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("sourcing subagent called")
    return build_product_subagent(
        name="sourcing",
        description=(
            "Owns product sourcing: link a supplier or vendor to a product, "
            "record a product average cost, and read supplier products, vendor "
            "products, average costs and GL mappings. Delegate here for "
            "anything about who supplies a product or what it costs. Product GL "
            "writes are rejected and handed to the accounting agent."
        ),
        system_prompt=SOURCING_SYSTEM_PROMPT,
        tools=SOURCING_TOOLS,
        skill_files=[
            "./skills/07-sourcing/07.1-supplier-product.md",
            "./skills/07-sourcing/07.2-product-average-cost.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
