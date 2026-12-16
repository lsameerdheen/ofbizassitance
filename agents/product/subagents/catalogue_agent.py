# subagents/catalogue_agent.py
"""Catalogue subagent - owns Clauses 5.1 / 5.2 of the product spec.

Delegated to by the parent when the user's intent is:
  - create a product and its attributes
  - update a product
  - manage product categories and catalogues
  - inspect a product
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import CATALOGUE_TOOLS
from subagents._common import CATALOGUE_SYSTEM_PROMPT
from subagents._factory import build_product_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("catalogue subagent called")
    return build_product_subagent(
        name="catalogue",
        description=(
            "Owns product master data: create a product and its attributes, "
            "update a product, create product categories and catalogues, add a "
            "product to a category or a category to a catalogue, and read a "
            "product with its attributes, categories, prices and sourcing. "
            "Delegate here for anything about the product record itself."
        ),
        system_prompt=CATALOGUE_SYSTEM_PROMPT,
        tools=CATALOGUE_TOOLS,
        skill_files=[
            "./skills/05-catalogue/05.1-product-create.md",
            "./skills/05-catalogue/05.2-product-category.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
