# subagents/pricing_agent.py
"""Pricing subagent - owns Clauses 6.1 / 6.2 of the product spec.

Delegated to by the parent when the user's intent is:
  - manage product prices and price rules
  - manage product promotions and promo codes
  - inspect a product's pricing
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from tools.ofbiz_tools import PRICING_TOOLS
from subagents._common import PRICING_SYSTEM_PROMPT
from subagents._factory import build_product_subagent


def as_compiled_subagent(*, checkpointer: Any = None, store: Any = None) -> dict:
    """Wrap as a CompiledSubAgent dict for create_deep_agent(subagents=[...])."""
    print("pricing subagent called")
    return build_product_subagent(
        name="pricing",
        description=(
            "Owns product pricing: create or re-price a product, create price "
            "rules, promotions and promo codes, and read a product's prices, "
            "rules and promotions. Delegate here for anything about product "
            "price, cost-to-customer or a promotion."
        ),
        system_prompt=PRICING_SYSTEM_PROMPT,
        tools=PRICING_TOOLS,
        skill_files=[
            "./skills/06-pricing/06.1-product-price.md",
            "./skills/06-pricing/06.2-product-promo.md",
        ],
        checkpointer=checkpointer,
        store=store,
    )
