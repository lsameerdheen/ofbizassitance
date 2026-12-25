# subagents/_factory.py
"""Factory shared by the three facility & inventory subagents.

Keeps model / backend / middleware wiring in one place so each subagent module
only declares its name, prompt, tools and skill scope.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_litellm import ChatLiteLLM

from facilityinventoryskills import FacilityInventorySkillMiddleware


SUPER_MODEL = ChatLiteLLM(
    custom_llm_provider="openai",
    model="lms-nvidia-nims",  # <--- Use the slash format required by LiteLLM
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


def build_facility_inventory_subagent(
    *,
    name: str,
    description: str,
    system_prompt: str,
    tools: list[Any],
    skill_files: list[str],
    checkpointer: Any = None,
    store: Any = None,
) -> dict:
    """Compile a Deep Agent and wrap it in the CompiledSubAgent dict shape."""
    middleware = FacilityInventorySkillMiddleware(
        skill_directory="./skills",
        file_paths=skill_files,
    )
    runnable = create_deep_agent(
        model=SUPER_MODEL,
        system_prompt=system_prompt,
        tools=tools,
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        middleware=[middleware],  # narrow skill scope
        checkpointer=checkpointer,
        store=store,
    )
    return {
        "name": name,
        "description": description,
        "runnable": runnable,
    }
